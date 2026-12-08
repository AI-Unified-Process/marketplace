<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Worked example: UC-001 Manage Persons

A use case whose actor (role `ADMIN`) lists persons, searches them, creates and edits one in a form, and deletes one
after confirming. The service Handover offers:

```text
Handover from spring-service (UC-001)
- PersonService.list(String search, Pageable pageable): Page<PersonRow>   sortable: lastName, firstName, email
- PersonService.get(long id): PersonForm                                   throws PersonNotFoundException
- PersonService.save(PersonForm form): long                                throws EmailAlreadyRegisteredException (A1)
- PersonService.delete(long id)
- PersonForm(Long id, @NotBlank String firstName, @NotBlank String lastName, @NotBlank @Email String email)
```

The specification words: "Person saved" (step 5), "Email already registered" (A1), "Person deleted" (step 8),
"No persons yet" (empty list), the confirmation "Delete person?" with "Delete" and "Cancel".

`PersonForm` is the service's input type and binds directly, so the page needs no form record of its own.

## Without htmx: one request, one page

```java
/** UC-001 Manage Persons. */
@Controller
@RequestMapping("/persons")
@PreAuthorize("hasRole('ADMIN')")
class ManagePersonsController {

    private final PersonService personService;

    ManagePersonsController(PersonService personService) {
        this.personService = personService;
    }

    @GetMapping
    String list(@RequestParam(required = false) String q,
                @PageableDefault(size = 20, sort = "lastName") Pageable pageable, Model model) {
        String search = q == null ? "" : q.strip();
        model.addAttribute("persons", personService.list(search, pageable));
        model.addAttribute("search", search);
        return "persons/list";
    }

    @GetMapping("/new")
    String create(Model model) {
        model.addAttribute("personForm", new PersonForm(null, "", "", ""));
        return "persons/form";
    }

    @GetMapping("/{id}/edit")
    String edit(@PathVariable long id, Model model) {
        model.addAttribute("personForm", personService.get(id));
        return "persons/form";
    }

    @PostMapping
    String save(@Valid @ModelAttribute("personForm") PersonForm form, BindingResult bindingResult,
                RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return "persons/form";
        }
        try {
            personService.save(form);
        } catch (EmailAlreadyRegisteredException e) {
            // UC-001 A1: the service rejects a second person with the same email.
            bindingResult.rejectValue("email", "uc001.email-registered", "Email already registered");
            return "persons/form";
        }
        redirectAttributes.addFlashAttribute("toasts", List.of(Toast.success("Person saved")));
        return "redirect:/persons";
    }

    @PostMapping("/{id}/delete")
    String delete(@PathVariable long id, RedirectAttributes redirectAttributes) {
        personService.delete(id);
        redirectAttributes.addFlashAttribute("toasts", List.of(Toast.success("Person deleted")));
        return "redirect:/persons";
    }
}
```

`templates/persons/list.html`:

```html
<!--/* UC-001 Manage Persons */-->
<!DOCTYPE html>
<html xmlns:th="http://www.thymeleaf.org" xmlns:sl="https://shadleaf.dev/sl"
      xmlns:layout="http://www.ultraq.net.nz/thymeleaf/layout" layout:decorate="~{layout}">
<head><title>Manage Persons</title></head>
<body>
<main layout:fragment="content">
  <h1>Persons</h1>
  <sl:button as="a" th:href="@{/persons/new}">New person</sl:button>

  <form id="person-search" role="search" method="get" th:action="@{/persons}">
    <sl:input type="search" name="q" th:value="${search}" aria-label="Search persons"/>
  </form>

  <div id="person-results">
    <sl:query-params except="q" form="person-search"/>
    <sl:table id="person-table" th:page="${persons}">
      <thead>
        <tr>
          <sl:table-head sort="firstName">First Name</sl:table-head>
          <sl:table-head sort="lastName">Last Name</sl:table-head>
          <sl:table-head sort="email">Email</sl:table-head>
          <sl:table-head align="end">Actions</sl:table-head>
        </tr>
      </thead>
      <tbody>
        <tr th:each="person : ${persons}" th:id="|person-${person.id}|">
          <td>[[${person.firstName}]]</td>
          <td>[[${person.lastName}]]</td>
          <td>[[${person.email}]]</td>
          <td data-align="end">
            <sl:button as="a" variant="ghost" size="sm" th:href="@{/persons/{id}/edit(id=${person.id})}">Edit</sl:button>
            <sl:button variant="ghost" size="sm" th:commandfor="|delete-person-${person.id}|" command="show-modal">
              Delete
            </sl:button>
            <sl:alert-dialog th:id="|delete-person-${person.id}|" size="sm">
              <sl:alert-dialog-header>
                <sl:alert-dialog-title>Delete person?</sl:alert-dialog-title>
              </sl:alert-dialog-header>
              <sl:alert-dialog-footer>
                <sl:alert-dialog-cancel>Cancel</sl:alert-dialog-cancel>
                <form method="post" th:action="@{/persons/{id}/delete(id=${person.id})}">
                  <sl:button type="submit" variant="destructive">Delete</sl:button>
                </form>
              </sl:alert-dialog-footer>
            </sl:alert-dialog>
          </td>
        </tr>
        <sl:table-empty colspan="4" th:if="${persons.empty}">No persons yet</sl:table-empty>
      </tbody>
    </sl:table>
    <div class="table-footer">
      <sl:pagination-summary th:page="${persons}"/>
      <div class="table-footer-controls">
        <sl:pagination-size th:page="${persons}"/>
        <sl:pagination th:page="${persons}"/>
      </div>
    </div>
  </div>
</main>
</body>
</html>
```

`templates/persons/form.html`:

```html
<!--/* UC-001 Manage Persons */-->
<!DOCTYPE html>
<html xmlns:th="http://www.thymeleaf.org" xmlns:sl="https://shadleaf.dev/sl"
      xmlns:layout="http://www.ultraq.net.nz/thymeleaf/layout" layout:decorate="~{layout}">
<head><title>Manage Persons</title></head>
<body>
<main layout:fragment="content">
  <h1 th:text="${personForm.id == null} ? 'New person' : 'Edit person'">Person</h1>
  <form id="person-form" th:fragment="person-form" th:object="${personForm}" th:action="@{/persons}" method="post"
        novalidate>
    <input type="hidden" th:field="*{id}">
    <sl:form-errors autofocus/>
    <sl:field-group>
      <sl:field th:field="*{firstName}">
        <sl:field-label>First Name</sl:field-label>
        <sl:input autocomplete="given-name" maxlength="100" required/>
        <sl:field-error/>
      </sl:field>
      <sl:field th:field="*{lastName}">
        <sl:field-label>Last Name</sl:field-label>
        <sl:input autocomplete="family-name" maxlength="100" required/>
        <sl:field-error/>
      </sl:field>
      <sl:field th:field="*{email}">
        <sl:field-label>Email</sl:field-label>
        <sl:input type="email" autocomplete="email" maxlength="254" required/>
        <sl:field-error/>
      </sl:field>
      <sl:button type="submit">Save</sl:button>
    </sl:field-group>
  </form>
</main>
</body>
</html>
```

Every step works with a plain browser request: the search is a GET form, sort and page are links, the form posts and
redirects, and the delete is a POST form inside the alert dialog.

## With htmx 4: the same pages, faster

Only when the project already loads htmx 4 and htmx-spring-boot. The search swaps the results while the actor types,
and the save answers without a page load. The plain requests above keep working unchanged.

The search form asks for the page's own URL and selects the results:

```html
<form id="person-search" role="search" method="get" th:action="@{/persons}"
      hx:get="@{/persons}" hx-trigger="input changed delay:300ms, search, submit" hx-sync="this:replace"
      hx-target="#person-results" hx-select="#person-results" hx-swap="outerHTML show:none" hx-push-url="true">
  <sl:input type="search" name="q" th:value="${search}" aria-label="Search persons"/>
</form>

<div id="person-results" th:fragment="results"
     hx-boost:inherited="true" hx-target:inherited="#person-results" hx-select:inherited="#person-results"
     hx-swap:inherited="outerHTML show:none">
  ...
</div>
```

The handlers answer an htmx request that wants a fragment with the fragment, and everything else as before:

```java
@GetMapping
String list(@RequestParam(required = false) String q,
            @PageableDefault(size = 20, sort = "lastName") Pageable pageable, HtmxRequest htmxRequest, Model model) {
    String search = q == null ? "" : q.strip();
    model.addAttribute("persons", personService.list(search, pageable));
    model.addAttribute("search", search);
    return wantsFragment(htmxRequest) ? "persons/list :: results" : "persons/list";
}

@PostMapping
String save(@Valid @ModelAttribute("personForm") PersonForm form, BindingResult bindingResult,
            HtmxRequest htmxRequest, RedirectAttributes redirectAttributes) {
    boolean fragment = wantsFragment(htmxRequest);
    if (!bindingResult.hasErrors()) {
        try {
            personService.save(form);
        } catch (EmailAlreadyRegisteredException e) {
            bindingResult.rejectValue("email", "uc001.email-registered", "Email already registered");
        }
    }
    if (bindingResult.hasErrors()) {
        // htmx: only the form is swapped, focus moves to the first error
        return fragment ? "persons/form :: person-form" : "persons/form";
    }
    redirectAttributes.addFlashAttribute("toasts", List.of(Toast.success("Person saved")));
    // htmx: HX-Redirect loads the list; htmx-spring-boot carries the flash attribute over
    return fragment ? "redirect:htmx:/persons" : "redirect:/persons";
}

static boolean wantsFragment(HtmxRequest request) {
    String target = request.getTarget();
    return request.isHtmxRequest()
            && !request.isHistoryRestoreRequest()
            && !(request.isBoosted() && (target == null || target.equals("body") || target.startsWith("body#")));
}
```

The form adds `hx:post="@{/persons}" hx-target="this" hx-swap="outerHTML"` next to its `th:action`. Never send the
confirmation as an `HX-Trigger` toast together with an `HX-Redirect`: the redirect loads another page, and the toast
is gone with the old one. Send it as the flash attribute, as above. A toast through `HX-Trigger` belongs to an answer
that stays on the page — a row deleted in place, a dialog closed with `sl-dialog-close`.
