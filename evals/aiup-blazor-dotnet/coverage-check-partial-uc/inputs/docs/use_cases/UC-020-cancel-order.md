# Use Case: Cancel Order

## Overview

**Use Case ID:** UC-020  
**Use Case Name:** Cancel Order  
**Primary Actor:** Customer  
**Goal:** The customer cancels an order they placed, so it is not shipped and not charged.  
**Trigger:** The customer chooses to cancel one of their orders.  
**Status:** Implemented  

**Requirements:** [FR-031, NFR-004](../requirements.md)

## Preconditions

- The customer is signed in.
- The customer has at least one order in status `Placed`.

## Main Success Scenario

1. The customer opens "My orders".
2. The system lists the customer's orders with their status.
3. The customer chooses "Cancel order" on an order in status `Placed`.
4. The system asks the customer to confirm the cancellation.
5. The customer confirms.
6. The system sets the order status to `Cancelled` and stores the cancellation timestamp.
7. The system shows "Order cancelled".

## Alternative Flows

### A1: Customer dismisses the confirmation

**Trigger:** The customer chooses "Keep order" instead of confirming (step 5)  
**Flow:**

1. The system closes the confirmation.
2. The order keeps its status `Placed`.
3. Use case ends.

### A2: Order already shipped

**Trigger:** The chosen order has status `Shipped` (step 3)  
**Flow:**

1. The system shows "Shipped orders cannot be cancelled." and leaves the order unchanged.
2. Use case ends.

## Postconditions

### Success Postconditions

- The order has status `Cancelled`.
- The cancellation timestamp is stored on the order.

### Failure Postconditions

- The order keeps the status it had before the attempt.

## Business Rules

### BR-001: Cancellation window

An order can be cancelled only within 24 hours of being placed. After that, the cancellation is rejected with
"The cancellation window has expired."

### BR-002: Only own orders

A customer can cancel only orders they placed themselves.
