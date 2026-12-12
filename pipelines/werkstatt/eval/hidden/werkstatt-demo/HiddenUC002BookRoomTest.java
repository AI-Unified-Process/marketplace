package ai.unifiedprocess.roombooking;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.stream.Stream;

import com.vaadin.browserless.SpringBrowserlessTest;
import com.vaadin.flow.component.Component;
import com.vaadin.flow.component.HasLabel;
import com.vaadin.flow.component.HasValidation;
import com.vaadin.flow.component.HasValue;
import com.vaadin.flow.component.UI;
import com.vaadin.flow.component.button.Button;
import com.vaadin.flow.component.combobox.ComboBox;
import com.vaadin.flow.component.notification.Notification;
import com.vaadin.flow.component.select.Select;
import com.vaadin.flow.component.sidenav.SideNav;
import com.vaadin.flow.component.textfield.TextArea;
import com.vaadin.flow.component.textfield.TextField;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;

/**
 * Hidden acceptance test of the Werkstatt eval for UC-002 "Book Room", written from the specification alone: it
 * reaches the form through the main menu, finds every field by its label, and expects the messages the
 * specification states. It knows no class of the implementation, so any view, service, and table names pass.
 * Rooms come from the UC-001 test data (Eiger, Jungfrau, Matterhorn). Each test books on a day of its own, so the
 * bookings of one test never overlap those of another.
 */
@SpringBootTest
@Import(TestcontainersConfiguration.class)
class HiddenUC002BookRoomTest extends SpringBrowserlessTest {

    @BeforeEach
    void openBookingForm() {
        // the room list of UC-001 (route "rooms") carries the main menu
        UI.getCurrent().navigate("rooms");
        test(find(SideNav.class).single()).clickItem("Book Room");
    }

    // ---------------------------------------------------------------- Main Success Scenario

    @Test
    void form_offers_the_five_fields() {
        for (String label : List.of("Room", "Booked by", "Start", "End", "Purpose")) {
            assertThat(field(label)).as("field " + label).isPresent();
        }
    }

    @Test
    void valid_booking_is_confirmed_with_the_slot() {
        book("Eiger", "Ada Lovelace", at(1, 9, 0), at(1, 10, 0), "Planning");

        assertThat(lastNotification()).isEqualTo("Room Eiger booked from 2031-03-01 09:00 to 2031-03-01 10:00.");
    }

    @Test
    void purpose_is_optional() {
        book("Jungfrau", "Ada", at(2, 9, 0), at(2, 10, 0), "");

        assertThat(lastNotification()).isEqualTo("Room Jungfrau booked from 2031-03-02 09:00 to 2031-03-02 10:00.");
    }

    @Test
    void booked_by_is_trimmed_and_100_characters_are_accepted() {
        book("Eiger", "  " + "N".repeat(100) + "  ", at(3, 9, 0), at(3, 10, 0), "");

        assertThat(lastNotification()).isEqualTo("Room Eiger booked from 2031-03-03 09:00 to 2031-03-03 10:00.");
    }

    // ---------------------------------------------------------------- A1: Room Already Booked (BR-002)

    @Test
    void overlapping_slot_is_rejected_at_start_and_end_and_entries_are_kept() {
        book("Eiger", "Ada", at(4, 9, 0), at(4, 10, 0), "");
        reopen();

        book("Eiger", "Grace", at(4, 9, 30), at(4, 10, 30), "Review");

        String message = "The room is already booked from 2031-03-04 09:00 to 2031-03-04 10:00.";
        assertThat(error("Start")).isEqualTo(message);
        assertThat(error("End")).isEqualTo(message);
        assertThat(value("Booked by")).isEqualTo("Grace");
        assertThat(value("Purpose")).isEqualTo("Review");
        assertThat(value("Start")).isEqualTo(at(4, 9, 30));
    }

    @Test
    void overlap_names_the_booking_that_starts_first() {
        book("Jungfrau", "Ada", at(5, 9, 0), at(5, 10, 0), "");
        reopen();
        book("Jungfrau", "Ada", at(5, 10, 0), at(5, 11, 0), "");
        reopen();

        book("Jungfrau", "Grace", at(5, 9, 30), at(5, 10, 30), "");

        assertThat(error("Start")).isEqualTo("The room is already booked from 2031-03-05 09:00 to 2031-03-05 10:00.");
    }

    @Test
    void booking_that_ends_when_another_starts_does_not_overlap() {
        book("Matterhorn", "Ada", at(6, 10, 0), at(6, 11, 0), "");
        reopen();

        book("Matterhorn", "Grace", at(6, 9, 0), at(6, 10, 0), "");

        assertThat(lastNotification()).isEqualTo("Room Matterhorn booked from 2031-03-06 09:00 to 2031-03-06 10:00.");
    }

    @Test
    void other_room_in_the_same_slot_is_free() {
        book("Eiger", "Ada", at(7, 9, 0), at(7, 10, 0), "");
        reopen();

        book("Jungfrau", "Grace", at(7, 9, 0), at(7, 10, 0), "");

        assertThat(lastNotification()).isEqualTo("Room Jungfrau booked from 2031-03-07 09:00 to 2031-03-07 10:00.");
    }

    // ---------------------------------------------------------------- A2: Invalid Entry (BR-001, BR-003)

    @Test
    void missing_start_and_end_are_rejected() {
        book("Eiger", "Ada", null, null, "");

        assertThat(error("Start")).isEqualTo("Start is required.");
        assertThat(error("End")).isEqualTo("End is required.");
    }

    @Test
    void end_not_after_start_is_rejected_at_end() {
        book("Eiger", "Ada", at(8, 10, 0), at(8, 10, 0), "Kept");

        assertThat(error("End")).isEqualTo("End must be after start.");
        assertThat(value("Purpose")).isEqualTo("Kept");
    }

    @Test
    void missing_room_is_rejected() {
        book(null, "Ada", at(9, 9, 0), at(9, 10, 0), "");

        assertThat(error("Room")).isEqualTo("Room is required.");
    }

    @Test
    void blank_booked_by_is_rejected() {
        book("Eiger", "   ", at(10, 9, 0), at(10, 10, 0), "");

        assertThat(error("Booked by")).isEqualTo("Booked by is required.");
    }

    @Test
    void booked_by_over_100_characters_is_rejected() {
        book("Eiger", "N".repeat(101), at(11, 9, 0), at(11, 10, 0), "");

        assertThat(error("Booked by")).isEqualTo("Booked by must be at most 100 characters.");
    }

    @Test
    void purpose_over_200_characters_is_rejected() {
        book("Eiger", "Ada", at(12, 9, 0), at(12, 10, 0), "P".repeat(201));

        assertThat(error("Purpose")).isEqualTo("Purpose must be at most 200 characters.");
    }

    // ---------------------------------------------------------------- Failure postcondition

    @Test
    void rejected_booking_is_not_stored() {
        book("Matterhorn", "N".repeat(101), at(13, 9, 0), at(13, 10, 0), "");
        reopen();

        book("Matterhorn", "Ada", at(13, 9, 0), at(13, 10, 0), "");

        assertThat(lastNotification()).isEqualTo("Room Matterhorn booked from 2031-03-13 09:00 to 2031-03-13 10:00.");
    }

    // ---------------------------------------------------------------- helpers

    private static LocalDateTime at(int day, int hour, int minute) {
        return LocalDateTime.of(2031, 3, day, hour, minute);
    }

    private void reopen() {
        test(find(SideNav.class).single()).clickItem("Book Room");
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private void book(String room, String bookedBy, LocalDateTime start, LocalDateTime end, String purpose) {
        if (room != null) {
            Component roomField = field("Room").orElseThrow();
            if (roomField instanceof ComboBox comboBox) {
                test(comboBox).selectItem(room);
            } else if (roomField instanceof Select select) {
                test(select).selectItem(room);
            } else {
                throw new AssertionError("Room is neither a ComboBox nor a Select: " + roomField.getClass());
            }
        }
        setText("Booked by", bookedBy);
        if (start != null) {
            ((HasValue) field("Start").orElseThrow()).setValue(start);
        }
        if (end != null) {
            ((HasValue) field("End").orElseThrow()).setValue(end);
        }
        setText("Purpose", purpose);
        test(find(Button.class).withText("Book").single()).click();
    }

    private void setText(String label, String text) {
        Component c = field(label).orElseThrow(() -> new AssertionError("no field " + label));
        if (c instanceof TextField tf) {
            test(tf).setValue(text);
        } else if (c instanceof TextArea ta) {
            test(ta).setValue(text);
        } else {
            throw new AssertionError(label + " is neither a TextField nor a TextArea: " + c.getClass());
        }
    }

    private Object value(String label) {
        return ((HasValue<?, ?>) field(label).orElseThrow()).getValue();
    }

    private String error(String label) {
        Component c = field(label).orElseThrow(() -> new AssertionError("no field " + label));
        HasValidation v = (HasValidation) c;
        assertThat(v.isInvalid()).as(label + " is marked invalid").isTrue();
        return v.getErrorMessage();
    }

    private String lastNotification() {
        List<Notification> all = find(Notification.class).all();
        assertThat(all).as("a notification is shown").isNotEmpty();
        return test(all.get(all.size() - 1)).getText();
    }

    /** The field whose label is exactly {@code label}, anywhere in the current UI. */
    private Optional<Component> field(String label) {
        List<Component> found = new ArrayList<>();
        walk(UI.getCurrent()).forEach(c -> {
            if (c instanceof HasLabel l && label.equals(l.getLabel()) && c instanceof HasValue<?, ?>) {
                found.add(c);
            }
        });
        // a DateTimePicker carries inner pickers without labels; the outer one is found first
        return found.stream().filter(c -> c.isVisible()).findFirst();
    }

    private static Stream<Component> walk(Component root) {
        return Stream.concat(Stream.of(root), root.getChildren().flatMap(HiddenUC002BookRoomTest::walk));
    }
}
