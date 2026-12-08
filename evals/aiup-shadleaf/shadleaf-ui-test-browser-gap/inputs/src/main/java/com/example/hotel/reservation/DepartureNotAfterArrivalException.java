package com.example.hotel.reservation;

/** UC-030 A1: the departure date is not after the arrival date. */
public class DepartureNotAfterArrivalException extends RuntimeException {

    public DepartureNotAfterArrivalException() {
        super("Departure must be after arrival.");
    }
}
