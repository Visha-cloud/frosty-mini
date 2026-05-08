Feature: Checkout Validation

  Scenario: User validates basket and checkout charges
    Given the user opens the Iceland website
    When the user accepts cookies
    And the user signs in with valid credentials
    And the user books a delivery slot using postcode
    And the user selects a random category
    And the user sorts products by price
    And the user adds products until basket total exceeds 25 pounds
    And the user opens the mini cart
    Then the mini cart should match the added products
    When the user captures basket charges
    And the user proceeds to checkout
    Then delivery charge and small basket fee should be correct