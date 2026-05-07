Feature: Checkout

  Scenario: User adds a random product and books delivery
    Given I open the home page
    And I accept cookies
    When I click on the sign in button
    And I login with valid credentials
    When I click on the Book a Delivery button
    And I enter the postcode
    Then I should see the postcode success message
    When I click on the Continue button
    And I select a random category
    And I sort the product listing by price order
    And I add a random product to the basket until the basket total is above £25
    Then I should see the product added to the basket
    And the product name, price and quantity should be correct in the basket
    # Changed 'And' (which inherits 'Then') to 'When' to match the @when decorator 
    # provided in the boilerplate test_checkout_steps.py.
    When I capture the basket total, delivery charge, small basket fee
    When I proceed to checkout
    Then the delivery charge and small basket fee should be correct in the shopping basket page
