package com.example.hotel.reservation;

import java.time.LocalDate;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.validation.annotation.Validated;

import com.example.hotel.guest.Guest;
import com.example.hotel.guest.GuestRepository;
import com.example.hotel.roomtype.RoomType;
import com.example.hotel.roomtype.RoomTypeRepository;

import jakarta.validation.Valid;

/** Booking and searching reservations. */
@Service
@Validated
@Transactional(readOnly = true)
public class ReservationService {

    private final ReservationRepository reservations;
    private final GuestRepository guests;
    private final RoomTypeRepository roomTypes;

    public ReservationService(ReservationRepository reservations, GuestRepository guests,
                              RoomTypeRepository roomTypes) {
        this.reservations = reservations;
        this.guests = guests;
        this.roomTypes = roomTypes;
    }

    /**
     * UC-030 steps 3–4: reserves the room type for the guest; A1 when the departure is not after the arrival.
     *
     * @throws IllegalArgumentException when the guest or the room type does not exist (a precondition of UC-030)
     */
    @Transactional
    public long book(@Valid BookRoom command) {
        // UC-030 BR-001: The departure date of a reservation is after its arrival date.
        if (!command.departureDate().isAfter(command.arrivalDate())) {
            throw new DepartureNotAfterArrivalException();
        }
        Guest guest = guests.findById(command.guestId())
                .orElseThrow(() -> new IllegalArgumentException("No guest " + command.guestId()));
        RoomType roomType = roomTypes.findById(command.roomTypeId())
                .orElseThrow(() -> new IllegalArgumentException("No room type " + command.roomTypeId()));
        Reservation reservation = reservations.save(new Reservation(guest, roomType, command.arrivalDate(),
                command.departureDate(), ReservationStatus.CONFIRMED));
        return reservation.getId();
    }

    /**
     * UC-031 steps 2–3: the reservations arriving between from and to, both included, cancelled ones left out, sorted
     * by arrival date and last name; the pageable's page and size count, its sort does not.
     */
    public Page<ReservationListItem> searchArrivals(LocalDate from, LocalDate to, Pageable pageable) {
        return reservations.findArrivals(from, to, PageRequest.of(pageable.getPageNumber(), pageable.getPageSize()));
    }
}
