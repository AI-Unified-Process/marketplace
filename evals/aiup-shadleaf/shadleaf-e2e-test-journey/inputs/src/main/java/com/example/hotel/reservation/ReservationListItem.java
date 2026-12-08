package com.example.hotel.reservation;

import java.time.LocalDate;

/** UC-031 step 2: a reservation arriving in the period, as the list shows it. */
public record ReservationListItem(Long id, String guestLastName, String guestFirstName, String roomTypeName,
                                  LocalDate arrivalDate, LocalDate departureDate) {
}
