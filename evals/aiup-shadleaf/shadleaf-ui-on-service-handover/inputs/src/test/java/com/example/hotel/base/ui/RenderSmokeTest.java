package com.example.hotel.base.ui;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import java.util.List;
import java.util.stream.Stream;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

import com.example.hotel.TestcontainersConfiguration;

/**
 * Renders every page once. Shadleaf checks a component's props only while it renders (an unknown variant, a missing
 * required prop, an icon button without an accessible name), so a template error shows only here, not at compile
 * time. The pages are found from the controllers: every GET mapping without a path variable.
 */
@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
class RenderSmokeTest {

    @Autowired
    MockMvc mockMvc;

    @Autowired
    @Qualifier("requestMappingHandlerMapping")
    RequestMappingHandlerMapping mappings;

    static Stream<String> extraPages() {
        return Stream.of("/guests?lastName=Ber", "/guests?sort=email,desc&size=5", "/reservations?from=2030-03-01&to=2030-03-31");
    }

    @Test
    void every_page_renders() throws Exception {
        List<String> pages = mappings.getHandlerMethods().keySet().stream()
                .filter(info -> info.getMethodsCondition().getMethods().isEmpty()
                        || info.getMethodsCondition().getMethods().contains(RequestMethod.GET))
                .flatMap(info -> info.getPatternValues().stream())
                .filter(pattern -> !pattern.contains("{") && !pattern.startsWith("/error"))
                .distinct()
                .sorted()
                .toList();
        assertThat(pages).contains("/login").hasSizeGreaterThan(1);

        for (String page : pages) {
            assertRenders(page);
        }
    }

    @ParameterizedTest
    @MethodSource("extraPages")
    void pages_with_parameters_render(String page) throws Exception {
        assertRenders(page);
    }

    @Test
    void pages_need_a_signed_in_front_desk_agent() throws Exception {
        MvcResult result = mockMvc.perform(get("/guests")).andReturn();

        assertThat(result.getResponse().getStatus()).isEqualTo(302);
        assertThat(result.getResponse().getRedirectedUrl()).endsWith("/login");
    }

    private void assertRenders(String page) throws Exception {
        MvcResult result = mockMvc.perform(get(page).with(user("frontdesk").roles("FRONT_DESK"))).andReturn();
        int status = result.getResponse().getStatus();
        assertThat(status).as("GET %s", page).isBetween(200, 399);
        if (status == 200) {
            assertThat(result.getResponse().getContentAsString()).as("GET %s", page).contains("</html>");
        }
        // the eval render check lists these lines, so its log shows which pages rendered
        System.out.println("RENDERED GET " + page + " " + status);
    }
}
