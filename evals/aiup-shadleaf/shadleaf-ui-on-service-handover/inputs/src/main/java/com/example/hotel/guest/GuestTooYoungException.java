package com.example.hotel.guest;

/** UC-020 A2: the guest is younger than eighteen years on the day of registration. */
public class GuestTooYoungException extends RuntimeException {

    public GuestTooYoungException() {
        super("The guest must be at least 18 years old");
    }
}
