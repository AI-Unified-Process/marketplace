package com.example.library.loan;

import java.time.LocalDate;

public record Loan(long id, long bookId, long memberId, LocalDate dueOn) {
}
