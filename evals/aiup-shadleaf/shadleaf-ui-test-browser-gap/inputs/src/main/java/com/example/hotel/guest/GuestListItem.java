package com.example.hotel.guest;

/** A guest as the lists show it: UC-021 step 3, and the guest selection of UC-030. */
public record GuestListItem(Long id, String firstName, String lastName, String email) {
}
