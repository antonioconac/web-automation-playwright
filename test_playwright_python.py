from asyncio.sslproto import add_flowcontrol_defaults

from playwright.sync_api import sync_playwright, Page, expect


def test_page(page:Page):
    page.goto("https://www.saucedemo.com/")

    #Check things from the login page
    expect(page).to_have_title("Swag Labs")
    expect(page).to_have_url("https://www.saucedemo.com/")

    page_header_title = page.locator("//div[@class='login_logo']")
    expect(page_header_title).to_contain_text("Swag Labs")

    default_username = page.get_by_placeholder("username")
    expect(default_username).to_have_value("")

    default_password = page.get_by_placeholder("Password")
    expect(default_password).to_have_value("")

    error_box = page.locator("//div[@class='error-message-container']")
    expect(error_box).to_be_empty()

    login_button = page.locator("id=login-button")
    expect(login_button).to_have_value("Login")

    accepted_usernames = page.locator("id=login_credentials")
    accepted_usernames = accepted_usernames.inner_text().split("\n")
    assert accepted_usernames[0] == "Accepted usernames are:"
    assert accepted_usernames[1:-1] == ["standard_user", "locked_out_user", "problem_user", "performance_glitch_user", "error_user", "visual_user"]

    accepted_passwords = page.locator("//div[@class='login_password']")
    accepted_passwords = accepted_passwords.inner_text().split("\n")
    assert accepted_passwords[0] == "Password for all users:"
    assert accepted_passwords[1] == "secret_sauce"

    default_username.fill("standard_user")
    default_password.fill("secret_sauce")
    login_button.click()

    page.wait_for_selector(".app_logo")
    inventory_page_title = page.locator(".app_logo")
    expect(inventory_page_title).to_contain_text("Swag Labs")

    hamburger_menu = page.locator("#react-burger-menu-btn")
    expect(hamburger_menu).to_be_visible()
    hamburger_menu.click()
    expect(hamburger_menu).to_be_visible()
    menu_items = page.locator(".bm-item-list a")
    expect(menu_items).to_have_text([
        "All Items",
        "About",
        "Logout",
        "Reset App State"
    ])

    close_button = page.locator("#react-burger-cross-btn")
    close_button.click()

    header_container = page.locator(".header_secondary_container").locator(".title")
    assert header_container.inner_text() == "Products"

    page_items = page.locator(".inventory_item")
    count_items = page_items.count()

    full_list = []
    for i in range(count_items):
        item = page_items.nth(i)
        items_dict = {"name": item.locator(".inventory_item_name").inner_text(),
                      "desc": item.locator(".inventory_item_desc").inner_text(),
                      "price": item.locator(".inventory_item_price").inner_text(),
                      "state": item.locator("button").inner_text()}
        full_list.append(items_dict)

    assert full_list == [{"name":"Sauce Labs Backpack", "desc":"carry.allTheThings() with the sleek, streamlined Sly Pack that melds uncompromising style with unequaled laptop and tablet protection.", "price":"$29.99", "state":"Add to cart"},
                         {"name":"Sauce Labs Bike Light", "desc":"A red light isn't the desired state in testing but it sure helps when riding your bike at night. Water-resistant with 3 lighting modes, 1 AAA battery included.","price": "$9.99", "state": "Add to cart"},
                         {"name":"Sauce Labs Bolt T-Shirt", "desc":"Get your testing superhero on with the Sauce Labs bolt T-shirt. From American Apparel, 100% ringspun combed cotton, heather gray with red bolt.", "price":"$15.99", "state":"Add to cart"},
                         {"name":"Sauce Labs Fleece Jacket", "desc":"It's not every day that you come across a midweight quarter-zip fleece jacket capable of handling everything from a relaxing day outdoors to a busy day at the office.", "price":"$49.99", "state":"Add to cart"},
                         {"name":"Sauce Labs Onesie", "desc":"Rib snap infant onesie for the junior automation engineer in development. Reinforced 3-snap bottom closure, two-needle hemmed sleeved and bottom won't unravel.", "price":"$7.99", "state":"Add to cart"},
                         {"name":"Test.allTheThings() T-Shirt (Red)", "desc":"This classic Sauce Labs t-shirt is perfect to wear when cozying up to your keyboard to automate a few tests. Super-soft and comfy ringspun combed cotton.", "price":"$15.99", "state":"Add to cart"}
                         ]

    #Check sorting mechanism
    sorting_button = page.locator(".product_sort_container")
    sorting_button_options = sorting_button.inner_text().split("\n")
    assert sorting_button_options == ["Name (A to Z)", "Name (Z to A)", "Price (low to high)", "Price (high to low)"]
    sorting_button.click()

    sort_by_name_options = {
        "Name (A to Z)" : ["Sauce Labs Backpack", "Sauce Labs Bike Light", "Sauce Labs Bolt T-Shirt", "Sauce Labs Fleece Jacket", "Sauce Labs Onesie", "Test.allTheThings() T-Shirt (Red)"],
        "Name (Z to A)": ["Test.allTheThings() T-Shirt (Red)", "Sauce Labs Onesie", "Sauce Labs Fleece Jacket", "Sauce Labs Bolt T-Shirt", "Sauce Labs Bike Light", "Sauce Labs Backpack"]
    }
    for option_by_name, expected_order in sort_by_name_options.items():
        sorting_button.select_option(label=option_by_name)
        names_list = []
        expect(page_items.nth(0).locator(".inventory_item_name")).to_have_text(expected_order[0])
        for i in range(count_items):
            item = page_items.nth(i)
            name = item.locator(".inventory_item_name").inner_text()
            names_list.append(name)
        assert names_list == expected_order

    sort_by_price_options = {
        "Price (low to high)": ["$7.99", "$9.99", "$15.99", "$15.99", "$29.99", "$49.99"],
        "Price (high to low)": ["$49.99", "$29.99", "$15.99", "$15.99", "$9.99", "$7.99"]
    }
    for option_by_price, expected_order in sort_by_price_options.items():
        sorting_button.select_option(label=option_by_price)
        prices_list = []
        expect(page_items.nth(0).locator(".inventory_item_price")).to_have_text(expected_order[0])
        for i in range(count_items):
            item = page_items.nth(i)
            price = item.locator(".inventory_item_price").inner_text()
            prices_list.append(price)
        assert prices_list == expected_order

    item_fleece_jacket = page.locator("id=add-to-cart-sauce-labs-fleece-jacket")
    item_bike_light = page.locator("id=add-to-cart-sauce-labs-bike-light")
    item_backpack = page.locator("id=add-to-cart-sauce-labs-backpack")
    item_fleece_jacket.click()
    item_bike_light.click()
    item_backpack.click()

    checkout_button = page.locator("id=shopping_cart_container")
    expect(checkout_button).to_have_text("3")
    checkout_button.click()

    expect(page).to_have_url("https://www.saucedemo.com/cart.html")

    assert header_container.inner_text() == "Your Cart"

    cart_item = page.locator(".cart_item")
    counted_items = cart_item.count()

    second_full_list = []
    for i in range(counted_items):
        aux_dict = {"quantity": cart_item.nth(i).locator(".cart_quantity").inner_text(),
                    "name": cart_item.nth(i).locator(".inventory_item_name").inner_text(),
                    "desc": cart_item.nth(i).locator(".inventory_item_desc").inner_text(),
                    "price": cart_item.nth(i).locator(".inventory_item_price").inner_text(),
                    "state": cart_item.nth(i).locator("button").inner_text()}
        second_full_list.append(aux_dict)

    assert second_full_list == [{"quantity": "1", "name":"Sauce Labs Fleece Jacket", "desc":"It's not every day that you come across a midweight quarter-zip fleece jacket capable of handling everything from a relaxing day outdoors to a busy day at the office.", "price":"$49.99", "state":"Remove"},
                         {"quantity": "1", "name":"Sauce Labs Bike Light", "desc":"A red light isn't the desired state in testing but it sure helps when riding your bike at night. Water-resistant with 3 lighting modes, 1 AAA battery included.","price": "$9.99", "state": "Remove"},
                         {"quantity": "1", "name":"Sauce Labs Backpack", "desc":"carry.allTheThings() with the sleek, streamlined Sly Pack that melds uncompromising style with unequaled laptop and tablet protection.", "price":"$29.99", "state":"Remove"}]

    checkout_button = page.get_by_role("button", name="checkout")
    expect(checkout_button).to_have_text("Checkout")
    checkout_button.click()

    expect(page).to_have_url("https://www.saucedemo.com/checkout-step-one.html")
    assert header_container.inner_text() == "Checkout: Your Information"

    first_name_field = page.get_by_placeholder("First Name")
    last_name_field = page.get_by_placeholder("Last Name")
    postal_code_field = page.get_by_placeholder("Zip/Postal Code")

    first_name_field.fill("John")
    last_name_field.fill("Smith")
    postal_code_field.fill("000000")

    continue_button = page.locator("id=continue")
    continue_button.click()

    expect(page).to_have_url("https://www.saucedemo.com/checkout-step-two.html")
    assert header_container.inner_text() == "Checkout: Overview"

    second_full_list = []
    for i in range(counted_items):
        aux_dict = {"quantity": cart_item.nth(i).locator(".cart_quantity").inner_text(),
                    "name": cart_item.nth(i).locator(".inventory_item_name").inner_text(),
                    "desc": cart_item.nth(i).locator(".inventory_item_desc").inner_text(),
                    "price": cart_item.nth(i).locator(".inventory_item_price").inner_text() }
        second_full_list.append(aux_dict)

    assert second_full_list == [{"quantity": "1", "name":"Sauce Labs Fleece Jacket", "desc":"It's not every day that you come across a midweight quarter-zip fleece jacket capable of handling everything from a relaxing day outdoors to a busy day at the office.", "price":"$49.99"},
                         {"quantity": "1", "name":"Sauce Labs Bike Light", "desc":"A red light isn't the desired state in testing but it sure helps when riding your bike at night. Water-resistant with 3 lighting modes, 1 AAA battery included.","price": "$9.99"},
                         {"quantity": "1", "name":"Sauce Labs Backpack", "desc":"carry.allTheThings() with the sleek, streamlined Sly Pack that melds uncompromising style with unequaled laptop and tablet protection.", "price":"$29.99"}]

    payment_info_label = page.locator("data-test=payment-info-label")
    expect(payment_info_label).to_have_text("Payment Information:")
    payment_info_value = page.locator("data-test=payment-info-value")
    expect(payment_info_value).to_have_text("SauceCard #31337")
    shipping_info_label = page.locator("data-test=shipping-info-label")
    expect(shipping_info_label).to_have_text("Shipping Information:")
    shipping_info_value = page.locator("data-test=shipping-info-value")
    expect(shipping_info_value).to_have_text("Free Pony Express Delivery!")

    price_total = page.locator("data-test=total-info-label")
    expect(price_total).to_have_text("Price Total")
    item_total = page.locator("data-test=subtotal-label")
    expect(item_total).to_have_text("Item total: $89.97")
    tax_total = page.locator("data-test=tax-label")
    expect(tax_total).to_have_text("Tax: $7.20")
    total_price = page.locator("data-test=total-label")
    expect(total_price).to_have_text("Total: $97.17")

    finish_button = page.get_by_role("button", name="finish")
    finish_button.click()

    expect(page).to_have_url("https://www.saucedemo.com/checkout-complete.html")
    expect(page.locator(".title")).to_have_text("Checkout: Complete!")

    expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")
    expect(page.locator(".complete-text")).to_have_text(
        "Your order has been dispatched, and will arrive just as fast as the pony can get there!"
    )

    back_home_button = page.get_by_role("button", name="Back Home")
    back_home_button.click()

    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(page.locator(".title")).to_have_text("Products")

    expect(hamburger_menu).to_be_visible()
    hamburger_menu.click()
    logout_button = page.locator("#logout_sidebar_link")
    logout_button.click()

    expect(page).to_have_url("https://www.saucedemo.com/")

    # page.wait_for_timeout(11000)

