from app.schemas.test_plan import TestPlan


def selector(test_id: str) -> dict:

    return {
        "strategy": "testid",
        "value": test_id,
    }


def step(
    step_id: str,
    description: str,
    action: str,
    **parameters,
) -> dict:

    return {
        "step_id": step_id,
        "description": description,
        "action": action,
        **parameters,
    }


def test_case(
    test_id: str,
    name: str,
    description: str,
    expected_behavior: str,
    steps: list[dict],
) -> dict:

    return {
        "test_id": test_id,
        "name": name,
        "description": description,
        "expected_behavior": expected_behavior,
        "steps": steps,
    }


def build_demoshop_plan() -> TestPlan:

    return TestPlan.model_validate({

        "plan_id": "demoshop-regression-v1",

        "name": "DemoShop Functional Regression Suite",

        "description": (
            "Verify storefront availability, "
            "authentication validation, product search, "
            "shopping cart calculations and navigation."
        ),

        "tests": [

            # TC-001: Homepage availability

            test_case(
                "TC-001",
                "Homepage loads successfully",
                "Verify storefront availability and core UI.",
                "The homepage returns HTTP 200 and displays "
                "the storefront and four products.",
                [
                    step(
                        "verify-http",
                        "Verify homepage HTTP status",
                        "assert_http_status",
                        expected=200,
                    ),
                    step(
                        "verify-storefront",
                        "Verify storefront visibility",
                        "assert_visible",
                        selector=selector("demo-shop"),
                    ),
                    step(
                        "verify-products",
                        "Verify initial product count",
                        "assert_count",
                        selector=selector("product-card"),
                        expected=4,
                    ),
                ],
            ),

            # TC-002: Empty credentials

            test_case(
                "TC-002",
                "Empty credentials are rejected",
                "Submit the login form without credentials.",
                "Login is rejected with a required-fields message.",
                [
                    step(
                        "submit-empty",
                        "Submit empty login form",
                        "click",
                        selector=selector("login-button"),
                    ),
                    step(
                        "verify-error",
                        "Verify required-fields error",
                        "assert_text",
                        selector=selector("login-error"),
                        expected="Email and password are required.",
                    ),
                    step(
                        "verify-no-login",
                        "Verify login did not succeed",
                        "assert_hidden",
                        selector=selector("login-success"),
                    ),
                ],
            ),

            # TC-003: Invalid email

            test_case(
                "TC-003",
                "Invalid email is rejected",
                "Submit an incorrectly formatted email address.",
                "Login is rejected with an email validation error.",
                [
                    step(
                        "fill-email",
                        "Enter invalid email",
                        "fill",
                        selector=selector("email-input"),
                        value="invalid-email",
                    ),
                    step(
                        "fill-password",
                        "Enter a demo password",
                        "fill",
                        selector=selector("password-input"),
                        value="Demo123!",
                    ),
                    step(
                        "submit-login",
                        "Submit login form",
                        "click",
                        selector=selector("login-button"),
                    ),
                    step(
                        "verify-error",
                        "Verify email validation message",
                        "assert_text",
                        selector=selector("login-error"),
                        expected="Please enter a valid email address.",
                    ),
                    step(
                        "verify-no-login",
                        "Verify login did not succeed",
                        "assert_hidden",
                        selector=selector("login-success"),
                    ),
                ],
            ),

            # TC-004: Incorrect password

            test_case(
                "TC-004",
                "Incorrect password is rejected",
                "Attempt login using a valid email "
                "and an incorrect password.",
                "Incorrect credentials must not "
                "authenticate the user.",
                [
                    step(
                        "fill-email",
                        "Enter registered demo email",
                        "fill",
                        selector=selector("email-input"),
                        value="demo@example.com",
                    ),
                    step(
                        "fill-password",
                        "Enter incorrect password",
                        "fill",
                        selector=selector("password-input"),
                        value="WrongPassword123!",
                    ),
                    step(
                        "submit-login",
                        "Submit incorrect credentials",
                        "click",
                        selector=selector("login-button"),
                    ),
                    step(
                        "verify-no-login",
                        "Verify authentication did not succeed",
                        "assert_hidden",
                        selector=selector("login-success"),
                    ),
                    step(
                        "verify-error",
                        "Verify invalid credentials message",
                        "assert_text",
                        selector=selector("login-error"),
                        expected="Invalid email or password.",
                    ),
                ],
            ),

            # TC-005: Product search

            test_case(
                "TC-005",
                "Search returns matching products",
                "Search the catalog for Headphones.",
                "Only the matching Headphones product is displayed.",
                [
                    step(
                        "search",
                        "Enter product search query",
                        "fill",
                        selector=selector("search-input"),
                        value="Headphones",
                    ),
                    step(
                        "verify-count",
                        "Verify matching product count",
                        "assert_count",
                        selector=selector("product-card"),
                        expected=1,
                    ),
                    step(
                        "verify-product",
                        "Verify Headphones is displayed",
                        "assert_visible",
                        selector=selector("add-headphones"),
                    ),
                ],
            ),

            # TC-006: Add product to cart

            test_case(
                "TC-006",
                "Product is added to cart",
                "Add one Headphones product to an empty cart.",
                "The cart contains one item and totals ₹500.",
                [
                    step(
                        "verify-empty",
                        "Verify initial cart count",
                        "assert_text",
                        selector=selector("cart-count"),
                        expected="0",
                    ),
                    step(
                        "add-product",
                        "Add Headphones to cart",
                        "click",
                        selector=selector("add-headphones"),
                    ),
                    step(
                        "verify-count",
                        "Verify cart item count",
                        "assert_text",
                        selector=selector("cart-count"),
                        expected="1",
                    ),
                    step(
                        "verify-total",
                        "Verify single-product total",
                        "assert_text",
                        selector=selector("cart-total"),
                        expected="₹500",
                    ),
                ],
            ),

            # TC-007: Cart quantity calculation

            test_case(
                "TC-007",
                "Cart total reflects product quantity",
                "Add Headphones and increase quantity to two.",
                "Two units priced at ₹500 each total ₹1000.",
                [
                    step(
                        "add-product",
                        "Add Headphones to cart",
                        "click",
                        selector=selector("add-headphones"),
                    ),
                    step(
                        "increase-quantity",
                        "Increase product quantity",
                        "click",
                        selector={
                            "strategy": "testid",
                            "value": "increase-quantity",
                            "scope": {
                                "strategy": "testid",
                                "value": "cart-item",
                            },
                        },
                    ),
                    step(
                        "verify-quantity",
                        "Verify product quantity",
                        "assert_text",
                        selector=selector("item-quantity"),
                        expected="2",
                    ),
                    step(
                        "verify-total",
                        "Verify total for two products",
                        "assert_text",
                        selector=selector("cart-total"),
                        expected="₹1000",
                    ),
                ],
            ),

            # TC-008: About page navigation

            test_case(
                "TC-008",
                "About page loads successfully",
                "Follow the About navigation link.",
                "The About page returns HTTP 200.",
                [
                    step(
                        "open-about",
                        "Click About navigation link",
                        "click",
                        selector=selector("about-link"),
                    ),
                    step(
                        "verify-http",
                        "Verify actual About HTTP response",
                        "assert_http_status",
                        expected=200,
                    ),
                ],
            ),
        ],
    })
