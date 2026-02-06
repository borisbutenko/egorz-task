import os
from pathlib import Path
from typing import Dict, List

import pytest
from dotenv import load_dotenv

from .bs_helpers import (
    BrowserStackSessionManager,
    activate_settings,
    enter_backup_code,
    enter_google_login,
    enter_google_password,
    finalize_google_auth,
    mark_stage,
    navigate_to_accounts,
    open_manage_accounts,
    press_home,
    search_markers_in_logs,
    tap_add_account_google,
        wait_for_password_field,
    wait_for_backup_field,
)

def _assert_markers_in_logs(manager: BrowserStackSessionManager, markers: List[str]) -> None:
    artifacts = manager.collect_logs()
    marker_results = search_markers_in_logs(artifacts.logs_dir, markers)
    missing = [marker for marker, found in marker_results.items() if not found]
    assert not missing, f"Missing stage markers in logs: {missing}"


@pytest.fixture(scope="function")
def bs_manager() -> BrowserStackSessionManager:
    manager = BrowserStackSessionManager(Path(__file__).with_name("browserstack.yml"))
    manager.ensure_driver()
    yield manager
    # Driver is closed during collect_logs; ensure cleanup if not called.
    if manager.driver:
        try:
            manager.collect_logs()
        except Exception:
            manager.driver.quit()


@pytest.fixture(scope="module")
def credentials() -> Dict[str, str]:
    load_dotenv(Path(__file__).with_name(".env"))
    return {
        "email": os.getenv("TEST_GOOGLE_EMAIL", ""),
        "password": os.getenv("TEST_GOOGLE_PASSWORD", ""),
        "backup_code": os.getenv("TEST_GOOGLE_BACKUP_CODE", ""),
    }


def test_stage1_open_settings(bs_manager: BrowserStackSessionManager):
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        assert "settings" in (driver.current_package or "").lower()
        markers.append(
            mark_stage(
                "STAGE1",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass


def test_stage2_open_accounts(bs_manager: BrowserStackSessionManager):
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        markers.append(
            mark_stage(
                "STAGE2",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        assert navigate_to_accounts(driver) or open_manage_accounts(driver), "Failed to open Accounts section"
        markers.append(
            mark_stage("STAGE2", "stage2-open-accounts", "Opened Accounts settings", {}, driver=driver)
        )
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass


def test_stage3_add_account_google(bs_manager: BrowserStackSessionManager):
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        markers.append(
            mark_stage(
                "STAGE3",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        assert navigate_to_accounts(driver) or open_manage_accounts(driver), "Failed to open Accounts section"
        markers.append(
            mark_stage("STAGE3", "stage2-open-accounts", "Opened Accounts settings", {}, driver=driver)
        )
        open_manage_accounts(driver)
        assert tap_add_account_google(driver), "Failed to tap Add account -> Google"
        markers.append(
            mark_stage("STAGE3", "stage3-add-account-google", "Tapped Add account Google", {}, driver=driver)
        )
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass


def test_stage4_enter_login(
    bs_manager: BrowserStackSessionManager, credentials: Dict[str, str]
):
    if not credentials["email"]:
        pytest.skip("TEST_GOOGLE_EMAIL is not set")
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        markers.append(
            mark_stage(
                "STAGE4",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        assert navigate_to_accounts(driver) or open_manage_accounts(driver), "Failed to open Accounts section"
        markers.append(
            mark_stage("STAGE4", "stage2-open-accounts", "Opened Accounts settings", {}, driver=driver)
        )
        open_manage_accounts(driver)
        assert tap_add_account_google(driver), "Failed to tap Add account -> Google"
        markers.append(
            mark_stage("STAGE4", "stage3-add-account-google", "Tapped Add account Google", {}, driver=driver)
        )
        assert enter_google_login(driver, credentials["email"]), "Failed to enter Google login"
        assert wait_for_password_field(driver), "Password field did not appear after login"
        markers.append(mark_stage("STAGE4", "stage4-enter-login", "Entered Google login", {}, driver=driver))
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass


def test_stage5_enter_password(
    bs_manager: BrowserStackSessionManager, credentials: Dict[str, str]
):
    if not credentials["password"]:
        pytest.skip("TEST_GOOGLE_PASSWORD is not set")
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        markers.append(
            mark_stage(
                "STAGE5",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        assert navigate_to_accounts(driver) or open_manage_accounts(driver), "Failed to open Accounts section"
        markers.append(
            mark_stage("STAGE5", "stage2-open-accounts", "Opened Accounts settings", {}, driver=driver)
        )
        open_manage_accounts(driver)
        assert tap_add_account_google(driver), "Failed to tap Add account -> Google"
        markers.append(
            mark_stage("STAGE5", "stage3-add-account-google", "Tapped Add account Google", {}, driver=driver)
        )
        assert enter_google_login(driver, credentials["email"]), "Failed to enter Google login"
        markers.append(mark_stage("STAGE5", "stage4-enter-login", "Entered Google login", {}, driver=driver))
        assert wait_for_password_field(driver), "Password field did not appear after login"
        assert enter_google_password(driver, credentials["password"]), "Failed to enter Google password"
        markers.append(
            mark_stage("STAGE5", "stage5-enter-password", "Entered Google password", {}, driver=driver)
        )
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass


def test_stage6_enter_backup_code(
    bs_manager: BrowserStackSessionManager, credentials: Dict[str, str]
):
    if not credentials["backup_code"]:
        pytest.skip("TEST_GOOGLE_BACKUP_CODE is not set")
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        markers.append(
            mark_stage(
                "STAGE6",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        assert navigate_to_accounts(driver) or open_manage_accounts(driver), "Failed to open Accounts section"
        markers.append(
            mark_stage("STAGE6", "stage2-open-accounts", "Opened Accounts settings", {}, driver=driver)
        )
        open_manage_accounts(driver)
        assert tap_add_account_google(driver), "Failed to tap Add account -> Google"
        markers.append(
            mark_stage("STAGE6", "stage3-add-account-google", "Tapped Add account Google", {}, driver=driver)
        )
        assert enter_google_login(driver, credentials["email"]), "Failed to enter Google login"
        markers.append(mark_stage("STAGE6", "stage4-enter-login", "Entered Google login", {}, driver=driver))
        assert wait_for_password_field(driver), "Password field did not appear after login"
        assert enter_google_password(driver, credentials["password"]), "Failed to enter Google password"
        markers.append(
            mark_stage("STAGE6", "stage5-enter-password", "Entered Google password", {}, driver=driver)
        )
        assert wait_for_backup_field(driver), "Backup code field did not appear after password"
        assert enter_backup_code(driver, credentials["backup_code"]), "Failed to enter backup code"
        markers.append(
            mark_stage("STAGE6", "stage6-enter-backup-code", "Entered backup code", {}, driver=driver)
        )
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass


def test_stage7_finalize_auth(bs_manager: BrowserStackSessionManager, credentials: Dict[str, str]):
    markers: List[str] = []
    driver = bs_manager.ensure_driver()
    artifacts = None
    try:
        press_home(driver)
        activate_settings(driver)
        markers.append(
            mark_stage(
                "STAGE7",
                "stage1-open-settings",
                "Opened Settings",
                {"package": driver.current_package},
                driver=driver,
            )
        )
        assert navigate_to_accounts(driver) or open_manage_accounts(driver), "Failed to open Accounts section"
        markers.append(
            mark_stage("STAGE7", "stage2-open-accounts", "Opened Accounts settings", {}, driver=driver)
        )
        open_manage_accounts(driver)
        assert tap_add_account_google(driver), "Failed to tap Add account -> Google"
        markers.append(
            mark_stage("STAGE7", "stage3-add-account-google", "Tapped Add account Google", {}, driver=driver)
        )
        if credentials["email"]:
            assert enter_google_login(driver, credentials["email"]), "Failed to enter Google login"
            markers.append(
                mark_stage("STAGE7", "stage4-enter-login", "Entered Google login", {}, driver=driver)
            )
        if credentials["password"]:
            assert wait_for_password_field(driver), "Password field did not appear after login"
            assert enter_google_password(driver, credentials["password"]), "Failed to enter Google password"
            markers.append(
                mark_stage("STAGE7", "stage5-enter-password", "Entered Google password", {}, driver=driver)
            )
        if credentials["backup_code"]:
            assert wait_for_backup_field(driver), "Backup code field did not appear"
            assert enter_backup_code(driver, credentials["backup_code"]), "Failed to enter backup code"
            markers.append(
                mark_stage("STAGE7", "stage6-enter-backup-code", "Entered backup code", {}, driver=driver)
            )
        assert finalize_google_auth(driver), "Failed to finalize Google auth"
        markers.append(
            mark_stage("STAGE7", "stage7-finalize-auth", "Finalize Google auth flow", {}, driver=driver)
        )
        _assert_markers_in_logs(bs_manager, markers)
    finally:
        if artifacts is None:
            try:
                bs_manager.collect_logs()
            except Exception:
                pass
