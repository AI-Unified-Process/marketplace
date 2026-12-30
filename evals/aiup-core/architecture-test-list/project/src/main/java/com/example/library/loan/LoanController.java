package com.example.library.loan;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LoanController {

    private final LoanService loanService;

    public LoanController(LoanService loanService) {
        this.loanService = loanService;
    }

    @GetMapping("/api/members/{memberId}/loans")
    public List<Loan> openLoans(@PathVariable long memberId) {
        return loanService.findOpenLoans(memberId);
    }
}
