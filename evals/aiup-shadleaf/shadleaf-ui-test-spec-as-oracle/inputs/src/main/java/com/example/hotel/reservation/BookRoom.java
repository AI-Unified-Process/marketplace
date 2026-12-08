package com.example.hotel.reservation;

import java.time.LocalDate;

import jakarta.validation.constraints.NotNull;

/** Input of UC-030 Book Room. */
public record BookRoom(
        @NotNull Long guestId,
        @NotNull Long roomTypeId,
        @NotNull LocalDate arrivalDate,
        @NotNull LocalDate departureDate) {
}
