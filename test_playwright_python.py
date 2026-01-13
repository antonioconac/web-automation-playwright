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


