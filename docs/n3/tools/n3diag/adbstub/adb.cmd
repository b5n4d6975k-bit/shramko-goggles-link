@echo off
rem n3diag adb stub (B007): never starts an adb server and never touches a device.
rem "version" succeeds, "devices" lists nothing, "kill-server" is a no-op; everything else is refused.
if /I "%~1"=="version" (echo Android Debug Bridge version 0.0.0 [n3diag stub: no adb server, no device access]& exit /b 0)
if /I "%~1"=="devices" (echo List of devices attached& echo.& exit /b 0)
if /I "%~1"=="kill-server" exit /b 0
echo n3diag adb stub: refused %* 1>&2
exit /b 1
