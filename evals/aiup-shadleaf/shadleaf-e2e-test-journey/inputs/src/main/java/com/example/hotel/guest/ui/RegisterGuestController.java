package com.example.hotel.guest.ui;

import java.util.List;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.springframework.web.util.UriComponentsBuilder;

import com.example.hotel.guest.EmailAlreadyRegisteredException;
import com.example.hotel.guest.GuestListItem;
import com.example.hotel.guest.GuestService;
import com.example.hotel.guest.GuestTooYoungException;
import com.example.hotel.guest.RegisterGuest;

import io.github.wimdeblauwe.shadleaf.toast.Toast;
import jakarta.validation.Valid;

/** UC-020 Register Guest. */
@Controller
@RequestMapping("/guests")
class RegisterGuestController {

    private final GuestService guestService;

    RegisterGuestController(GuestService guestService) {
        this.guestService = guestService;
    }

    @GetMapping("/new")
    String form(Model model) {
        model.addAttribute("registerGuest", new RegisterGuest(null, null, null, null));
        return "guests/register";
    }

    @PostMapping
    String register(@Valid @ModelAttribute("registerGuest") RegisterGuest form, BindingResult bindingResult,
                    RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return "guests/register";
        }
        GuestListItem guest;
        try {
            guest = guestService.register(form);
        } catch (EmailAlreadyRegisteredException e) {
            bindingResult.rejectValue("email", "uc020.email-already-registered", "Email already registered");
            return "guests/register";
        } catch (GuestTooYoungException e) {
            bindingResult.rejectValue("dateOfBirth", "uc020.guest-too-young", "The guest must be at least 18 years old");
            return "guests/register";
        }
        redirectAttributes.addFlashAttribute("toasts", List.of(Toast.success("Guest registered")));
        // step 5: the list shows the new guest
        return "redirect:" + UriComponentsBuilder.fromPath("/guests")
                .queryParam("lastName", guest.lastName())
                .encode()
                .toUriString();
    }
}
