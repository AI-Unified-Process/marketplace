package ai.unifiedprocess.roombooking.oracle;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;

import ai.unifiedprocess.roombooking.room.domain.Room;
import ai.unifiedprocess.roombooking.room.service.RoomService;
import com.vaadin.flow.component.button.Button;
import com.vaadin.flow.component.combobox.ComboBox;
import com.vaadin.flow.component.datetimepicker.DateTimePicker;
import com.vaadin.flow.component.notification.Notification;
import com.vaadin.flow.component.orderedlayout.VerticalLayout;
import com.vaadin.flow.component.textfield.TextArea;
import com.vaadin.flow.component.textfield.TextField;
import com.vaadin.flow.router.Menu;
import com.vaadin.flow.router.Route;
import org.springframework.jdbc.core.simple.JdbcClient;

/** Oracle of the Werkstatt eval (selfcheck.py only): UC-002 Book Room, written from the specification. */
@Route("oracle-booking")
@Menu(title = "Book Room", order = 2)
public class OracleBookRoomView extends VerticalLayout {

    private static final DateTimeFormatter FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    private final JdbcClient jdbc;
    private final ComboBox<Room> room = new ComboBox<>("Room");
    private final TextField bookedBy = new TextField("Booked by");
    private final DateTimePicker start = new DateTimePicker("Start");
    private final DateTimePicker end = new DateTimePicker("End");
    private final TextArea purpose = new TextArea("Purpose");

    public OracleBookRoomView(RoomService rooms, JdbcClient jdbc) {
        this.jdbc = jdbc;
        room.setItems(rooms.findAll());
        room.setItemLabelGenerator(Room::name);
        add(room, bookedBy, start, end, purpose, new Button("Book", e -> book()));
    }

    private void book() {
        for (com.vaadin.flow.component.HasValidation f
                : List.<com.vaadin.flow.component.HasValidation>of(room, bookedBy, start, end, purpose)) {
            f.setInvalid(false);
        }
        String name = bookedBy.getValue() == null ? "" : bookedBy.getValue().strip();
        String text = purpose.getValue() == null ? "" : purpose.getValue();
        boolean ok = true;
        if (room.getValue() == null) ok = reject(room, "Room is required.");
        if (name.isEmpty()) ok = reject(bookedBy, "Booked by is required.");
        else if (name.length() > 100) ok = reject(bookedBy, "Booked by must be at most 100 characters.");
        if (text.length() > 200) ok = reject(purpose, "Purpose must be at most 200 characters.");
        LocalDateTime s = start.getValue(), en = end.getValue();
        if (s == null) ok = reject(start, "Start is required.");
        if (en == null) ok = reject(end, "End is required.");
        else if (s != null && !en.isAfter(s)) ok = reject(end, "End must be after start.");
        if (!ok) return;
        var first = jdbc.sql("select starts_at, ends_at from oracle_booking where room_id = ? and starts_at < ? and ends_at > ?"
                        + " order by starts_at limit 1")
                .params(room.getValue().id(), en, s)
                .query((rs, i) -> new LocalDateTime[] {rs.getTimestamp(1).toLocalDateTime(), rs.getTimestamp(2).toLocalDateTime()})
                .optional();
        if (first.isPresent()) {
            String msg = "The room is already booked from " + first.get()[0].format(FORMAT) + " to "
                    + first.get()[1].format(FORMAT) + ".";
            reject(start, msg);
            reject(end, msg);
            return;
        }
        jdbc.sql("insert into oracle_booking (room_id, booked_by, starts_at, ends_at, purpose) values (?, ?, ?, ?, ?)")
                .params(room.getValue().id(), name, s, en, text.isEmpty() ? null : text).update();
        Notification.show("Room " + room.getValue().name() + " booked from " + s.format(FORMAT) + " to "
                + en.format(FORMAT) + ".");
    }

    private static boolean reject(com.vaadin.flow.component.HasValidation field, String message) {
        field.setErrorMessage(message);
        field.setInvalid(true);
        return false;
    }
}
