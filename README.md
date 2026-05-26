# Pricing & Order Services with Graftcode

A robust, backend-oriented Python solution demonstrating service boundary design, dynamic business rules processing, and remote procedure call integration using **Graftcode Gateway** (plans).

This project implements a modular e-commerce flow consisting of a **Pricing Service** and an **Order Service**, designed to seamlessly transition between a local modular monolith and a distributed microservices architecture using Graftcode's native capabilities.

---

## 🏗 Architecture & Core Technical Decisions

### 1. Dynamic Rule Engine (Strategy Pattern)
Pricing rules are strictly isolated from the core calculation logic. I implemented a dynamic, JSON-driven Rule Engine using `pydantic` for data validation and Python's built-in `operator` module for safe evaluation.
* **Flexibility:** New rules (e.g., season-based, promo codes) can be added simply by modifying `rules.json` without altering Python code.
* **Context-Aware:** The engine dynamically checks the `context` (order details like quantity or customer type) and falls back to `Product` attributes, making it highly extensible.

### 2. Money Representation (`Decimal`)
To prevent floating-point precision errors (critical in e-commerce), all financial calculations utilize Python's `decimal.Decimal`. Rounding (`ROUND_HALF_UP`) is explicitly applied only at the very end of the calculation pipeline to ensure mathematical correctness.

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

```bash
pytest
```

## Graftcode Integration: Encountered Obstacles & Limitations

During the integration process with Graftcode, multiple critical constraints and environment issues were encountered. Despite an extensive debugging session, the integration remains blocked. 

The core issue lies within the Graftcode packaging toolchain (`gg`): utilization of certain standard Python features and design patterns causes the tool to generate corrupted packages. Consequently, the internal Graftcode PyPI server fails with a **500 Internal Server Error** when attempting to fetch the generated package.

### 1. Code Constructs Triggering PyPI 500 Errors
The internal Graftcode PyPI artifact registry fails to serve the built package if the codebase utilizes any of the following features:
* **Data Validation & Structuring:** Using `Pydantic` models or native `dataclasses` breaks the package delivery (PyPI 500).
    * *Workaround applied:* Refactored types to standard Python classes and modified the discount rules engine to remove `dict` type parameters.
* **Standard Library Types:** Using `Decimal` or `StrEnum` types prevents successful package fetching.
    * *Workaround applied:* Replaced `Decimal` with primitive `float` and removed `StrEnum` usage.
* **Exception Inheritance:** Inheriting from the built-in `Exception` class to create custom exceptions breaks the package build.
    * *Workaround applied:* Removed custom exception classes and reverted to native Python exceptions.

### 2. Packaging & Import Resolution Issues
* **Local Environment Success:** All `Dockerfiles` are fully functional and the application runs perfectly in the local Docker environment. The failures are strictly isolated to the Graftcode toolchain and its remote registry.
* **Broken Import Resolution:** The packaging tool fails to resolve both absolute and relative imports. Consolidating the codebase into just two modules did not resolve the issue. The generated packages contain incorrect absolute imports pointing to non-existent packages, which crashes the `gg` command inside the container.
* **Global Scope Constraints:** Using global attributes or variables triggers an `OSError` during package installation:
    ```text
    ERROR: Could not install packages due to an OSError: Invalid argument: venv\\Lib\\site-packages\\graft_pypi_energy_platform\\<graftcode_protocol_models_unified_graft_model_unifiedgraftmodel object at 0x72e414b50070>.py
    ```
    * *Status:* Global variables must be completely avoided.

### 3. Runtime & Execution Issues (Vision)
* **Function Invocation Failure:** While module-level functions are visible in `Vision`, executing them consistently throws the following error:
    ```text
    Error trying to execute Exception: Invalid function name format. Expected a fully qualified name like 'module_name.function_name'.
    ```
    * *Workaround applied:* Refactored standalone functions into classes utilizing `@staticmethod`.

---

### Current Status
The integration is currently **non-functional**. While the local Docker setup works as intended, the Graftcode packaging toolchain cannot properly process standard Python paradigms (Pydantic, dataclasses, exceptions, imports). This results in corrupted artifacts that crash the internal PyPI server during deployment.