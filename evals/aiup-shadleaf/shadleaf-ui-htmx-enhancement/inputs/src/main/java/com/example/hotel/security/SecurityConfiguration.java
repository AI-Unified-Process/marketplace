package com.example.hotel.security;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.provisioning.InMemoryUserDetailsManager;
import org.springframework.security.web.SecurityFilterChain;

/**
 * Every page is for the front desk agent (role {@code FRONT_DESK}), signed in with the login form. The user is a demo
 * account kept in memory.
 */
@Configuration(proxyBeanMethods = false)
public class SecurityConfiguration {

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
                .authorizeHttpRequests(requests -> requests
                        // Shadleaf serves its stylesheet, scripts, and icons under /shadleaf/**; the login page needs them.
                        .requestMatchers("/shadleaf/**", "/css/**", "/favicon.svg").permitAll()
                        .anyRequest().hasRole("FRONT_DESK"))
                .formLogin(login -> login.loginPage("/login").permitAll())
                .logout(logout -> logout.permitAll());
        return http.build();
    }

    @Bean
    UserDetailsService users() {
        return new InMemoryUserDetailsManager(User.withUsername("frontdesk")
                .password("{noop}frontdesk")
                .roles("FRONT_DESK")
                .build());
    }
}
