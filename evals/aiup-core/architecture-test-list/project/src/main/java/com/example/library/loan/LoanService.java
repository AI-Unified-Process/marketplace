package com.example.library.loan;

import java.time.LocalDate;
import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class LoanService {

    private final LoanRepository loanRepository;

    public LoanService(LoanRepository loanRepository) {
        this.loanRepository = loanRepository;
    }

    @Transactional(readOnly = true)
    public List<Loan> findOpenLoans(long memberId) {
        return loanRepository.findOpenByMember(memberId);
    }

    @Transactional
    public void lend(long bookId, long memberId) {
        loanRepository.insert(bookId, memberId, LocalDate.now().plusWeeks(4));
    }
}
