package com.example.library.loan;

import java.time.LocalDate;
import java.util.List;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
public class LoanRepository {

    private final JdbcClient jdbcClient;

    public LoanRepository(JdbcClient jdbcClient) {
        this.jdbcClient = jdbcClient;
    }

    public List<Loan> findOpenByMember(long memberId) {
        return jdbcClient.sql("SELECT id, book_id, member_id, due_on FROM loan WHERE member_id = ? AND returned_on IS NULL")
                .param(memberId).query(Loan.class).list();
    }

    public void insert(long bookId, long memberId, LocalDate dueOn) {
        jdbcClient.sql("INSERT INTO loan (book_id, member_id, due_on) VALUES (?, ?, ?)")
                .params(bookId, memberId, dueOn).update();
    }
}
