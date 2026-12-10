package com.example.hotel.base.ui;

import java.io.IOException;

import org.htmlunit.WebClient;
import org.htmlunit.html.DomElement;
import org.htmlunit.html.HtmlButton;
import org.htmlunit.html.HtmlElement;
import org.htmlunit.html.HtmlLabel;
import org.htmlunit.html.HtmlPage;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.htmlunit.MockMvcWebClientBuilder;

/**
 * HtmlUnit on MockMvc, with JavaScript off: the page as a browser without JavaScript gets it, which every step of a
 * Shadleaf page must work in. Elements are located by what the actor sees (labels, button texts) or by the ids the
 * pages give them, never by the library's classes.
 */
public final class PageTestSupport {

    private PageTestSupport() {
    }

    public static WebClient webClient(MockMvc mockMvc) {
        WebClient webClient = MockMvcWebClientBuilder.mockMvcSetup(mockMvc).build();
        webClient.getOptions().setJavaScriptEnabled(false);
        webClient.getOptions().setCssEnabled(false);
        return webClient;
    }

    /** The control the label with this exact text points at. */
    @SuppressWarnings("unchecked")
    public static <T extends HtmlElement> T control(HtmlPage page, String label) {
        HtmlLabel found = page.<HtmlLabel>getByXPath("//label").stream()
                .filter(l -> l.asNormalizedText().equals(label))
                .findFirst()
                .orElseThrow(() -> new AssertionError("No label " + label));
        return (T) page.getElementById(found.getForAttribute());
    }

    /** Submits the form with the submit button of this text and returns the page the answer shows. */
    public static HtmlPage submit(HtmlPage page, String buttonText) throws IOException {
        return page.<HtmlButton>getByXPath("//button[@type='submit']").stream()
                .filter(b -> b.asNormalizedText().equals(buttonText))
                .findFirst()
                .orElseThrow(() -> new AssertionError("No button " + buttonText))
                .click();
    }

    /** The error message shown for the control: the element its aria-describedby names that ends in "-error". */
    public static String fieldError(HtmlPage page, DomElement control) {
        for (String id : control.getAttribute("aria-describedby").split("\\s+")) {
            if (id.endsWith("-error")) {
                return page.getElementById(id).asNormalizedText();
            }
        }
        throw new AssertionError("No error shown for " + control.getId());
    }

    /** The titles of the toasts the page shows. */
    public static String toasts(HtmlPage page) {
        return page.getElementById("toaster").asNormalizedText();
    }
}
