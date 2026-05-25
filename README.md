# Pricing & Order Services with Graftcode

A robust, backend-oriented Python solution demonstrating service boundary design, dynamic business rules processing, and remote procedure call integration using **Graftcode Gateway**.

This project implements a modular e-commerce flow consisting of a **Pricing Service** and an **Order Service**, designed to seamlessly transition between a local modular monolith and a distributed microservices architecture using Graftcode's native capabilities.

---

## 🏗 Architecture & Core Technical Decisions

### 1. Dynamic Rule Engine (Strategy Pattern)
Pricing rules are strictly isolated from the core calculation logic. I implemented a dynamic, JSON-driven Rule Engine using `pydantic` for data validation and Python's built-in `operator` module for safe evaluation.
* **Flexibility:** New rules (e.g., season-based, promo codes) can be added simply by modifying `rules.json` without altering Python code.
* **Context-Aware:** The engine dynamically checks the `context` (order details like quantity or customer type) and falls back to `Product` attributes, making it highly extensible.

### 2. Money Representation (`Decimal`)
To prevent floating-point precision errors (critical in e-commerce), all financial calculations utilize Python's `decimal.Decimal`. Rounding (`ROUND_HALF_UP`) is explicitly applied only at the very end of the calculation pipeline to ensure mathematical correctness.

### 3. Local vs. Remote (The Graftcode Way)
Instead of writing custom `Adapter` or `Port` interfaces to switch between local and remote execution, this solution embraces Graftcode's native paradigm:
* The Order Service directly imports the generated Graft (`from graft_pricing import calculate_price`).
* The decision whether to execute the code in-memory (Monolith) or over the Hypertube TCP protocol (Microservices) is entirely delegated to the `gg` CLI configuration and environment setup. This keeps the business logic completely infrastructure-agnostic.

### 4. Alpha Tooling Pragmatism (Single Module Design)
Given that Graftcode's Module Analyzer is currently in an Alpha stage (relying on AST/`inspect` parsing), complex class hierarchies or deep cross-module imports of system classes can disrupt the Gateway registration. To ensure maximum stability and seamless integration with the tool, the core pricing logic and API exposure are consciously kept within a streamlined `service.py` module.


## 🛡️ Edge Cases Addressed

* **Discount Caps:** Multiple applicable discounts stack additively but are hard-capped at a maximum of 20% to prevent business logic exploitation.
* **Missing/Invalid Data:** Strict validation raises explicit errors (`ProductNotFoundError`, `InvalidQuantityError`) before any calculation begins.
* **Partial Failure Handling:** If the Pricing Service is unavailable (network partition) or returns an error, the Order Service catches the exception. A clean `OrderCreationError` is raised, ensuring no invalid or zero-cost orders are persisted to the in-memory database.


## 🔄 Versioning & Compatibility Strategy

As the Pricing API evolves, maintaining backward compatibility via Graftcode is essential. My approach to versioning would follow the **Additive Changes Only** principle:
1. **Adding Fields:** New parameters (e.g., `promo_code`) should be added as optional parameters with safe default values.
2. **Signature Overhauls:** If a method requires a completely different signature (e.g., accepting a list of items instead of a single `product_id`), the existing `calculate_price` method remains intact while a new method (e.g., `calculate_cart_price`) is exposed. 
3. **Deprecation:** Old methods would log deprecation warnings before eventual removal in a major version bump.


## 🚀 Setup & Execution

### Prerequisites
* **Python 3.13+**
* **`uv`** (Recommended dependency manager for fast resolution) or `pip`

### Installation
Clone the repository and install the required dependencies:

```bash
# Using uv (recommended)
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### Running Tests

The project includes a suite of unit tests covering price calculations, dynamic discount combinations, limit caps, and error handling.

Execute the tests using pytest: