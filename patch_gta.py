#!/usr/bin/env python3
"""Patch playgta5 index.html with DualSense vehicle engine, URL auto-defaults, and settings reload."""
import sys
from pathlib import Path

TARGET = Path("/Users/parthsingh/playgta5-2/mirror/playgta5.com/index.html")

def apply_patch(dry_run=False):
    if not TARGET.is_file():
        print(f"Error: Target file not found at {TARGET}")
        return False

    content = TARGET.read_text(encoding="utf-8")

    # 1. Settings Modal Reload Bug
    old_settings = """\ttry {
\t\tconst memBc = new BroadcastChannel('game-mem');
\t\tsetInterval(() => { memBc.postMessage('trim'); }, 15000);
\t} catch (e) {}
});"""
    new_settings = """\ttry {
\t\tconst memBc = new BroadcastChannel('game-mem');
\t\tsetInterval(() => { memBc.postMessage('trim'); }, 15000);
\t} catch (e) {}
\tlocation.href = targetUrl.toString();
});"""

    if old_settings not in content:
        print("Warning: Settings handler pattern not found or already patched.")
    else:
        content = content.replace(old_settings, new_settings, 1)
        print("Fix 1: Settings reload bug patched.")

    # 2. Auto-Redirect Default URL
    old_script_start = """<script type="module">
// Page of the browser build. The engine runs in a dedicated worker (loader.js: its "main thread", where the static constructors and
// main() run and which may block); the page only owns the canvas, which is transferred to that worker and on to the GPU worker.
// Query string: ?args=-flag1,-flag2=value (added to the engine command line), ?shot=N (screenshot of every N-th present to the dev server).
const q = new URLSearchParams(location.search);"""

    new_script_start = """<script type="module">
// Auto-Redirect Default URL for Stable FPS & Lighting if no query parameters provided
if (!location.search || location.search === '?') {
\thistory.replaceState(null, '', '?low=1&scale=0.75&fps=30&res=1280x720');
}
// Page of the browser build. The engine runs in a dedicated worker (loader.js: its "main thread", where the static constructors and
// main() run and which may block); the page only owns the canvas, which is transferred to that worker and on to the GPU worker.
// Query string: ?args=-flag1,-flag2=value (added to the engine command line), ?shot=N (screenshot of every N-th present to the dev server).
const q = new URLSearchParams(location.search);"""

    if old_script_start not in content:
        print("Warning: Script start pattern not found or already patched.")
    else:
        content = content.replace(old_script_start, new_script_start, 1)
        print("Fix 2: Default URL redirect patched.")

    # 3. DualSense Foot vs Vehicle State Machine
    old_gamepad_engine = """\t\tlet activeGamepad = null;
\t\tconst hudControllerEl = document.getElementById('hud-controller');
\t\tconst gamepadHeldKeys = new Set();

\t\twindow.addEventListener('gamepadconnected', (e) => {
\t\t\tactiveGamepad = e.gamepad;
\t\t\tif (hudControllerEl) {
\t\t\t\tconst name = e.gamepad.id.split('(')[0].trim() || 'Gamepad';
\t\t\t\thudControllerEl.textContent = '🎮 ' + name;
\t\t\t}
\t\t\tif (e.gamepad.id.toLowerCase().includes('switch') || e.gamepad.id.includes('057e')) {
\t\t\t\tconfig.switchLayout = true;
\t\t\t}
\t\t});

\t\twindow.addEventListener('gamepaddisconnected', () => {
\t\t\tactiveGamepad = null;
\t\t\tif (hudControllerEl) hudControllerEl.textContent = '⌨️ Mouse & Keyboard';
\t\t\tfor (const vk of gamepadHeldKeys) Atomics.store(keys, vk, 0);
\t\t\tgamepadHeldKeys.clear();
\t\t\tAtomics.and(w, BTN, ~5);
\t\t});"""

    new_gamepad_engine = """\t\tlet activeGamepad = null;
\t\tlet vehicleMode = false;
\t\tlet prevDown = false;
\t\tlet prevY = false;

\t\tconst hudControllerEl = document.getElementById('hud-controller');
\t\tconst gamepadHeldKeys = new Set();

\t\tconst updateHudName = () => {
\t\t\tif (!hudControllerEl) return;
\t\t\tif (!activeGamepad) { hudControllerEl.textContent = '⌨️ Mouse & Keyboard'; return; }
\t\t\tconst name = activeGamepad.id.split('(')[0].trim() || 'Gamepad';
\t\t\thudControllerEl.textContent = '🎮 ' + name + (vehicleMode ? ' [Car]' : ' [Foot]');
\t\t};

\t\twindow.addEventListener('gamepadconnected', (e) => {
\t\t\tactiveGamepad = e.gamepad;
\t\t\tupdateHudName();
\t\t\tif (e.gamepad.id.toLowerCase().includes('switch') || e.gamepad.id.includes('057e')) {
\t\t\t\tconfig.switchLayout = true;
\t\t\t}
\t\t});

\t\twindow.addEventListener('gamepaddisconnected', () => {
\t\t\tactiveGamepad = null;
\t\t\tupdateHudName();
\t\t\tfor (const vk of gamepadHeldKeys) Atomics.store(keys, vk, 0);
\t\t\tgamepadHeldKeys.clear();
\t\t\tAtomics.and(w, BTN, ~5);
\t\t});"""

    if old_gamepad_engine not in content:
        print("Warning: Gamepad engine header not found or already patched.")
    else:
        content = content.replace(old_gamepad_engine, new_gamepad_engine, 1)
        print("Fix 3A: Gamepad engine header & updateHudName patched.")

    old_poll = """\t\t\tif (!activeGamepad) {
\t\t\t\tactiveGamepad = gp;
\t\t\t\tif (hudControllerEl) {
\t\t\t\t\tconst name = gp.id.split('(')[0].trim() || 'Gamepad';
\t\t\t\t\thudControllerEl.textContent = '🎮 ' + name;
\t\t\t\t}
\t\t\t}"""

    new_poll = """\t\t\tif (!activeGamepad) {
\t\t\t\tactiveGamepad = gp;
\t\t\t\tupdateHudName();
\t\t\t}"""

    if old_poll not in content:
        print("Warning: Poll activeGamepad check not found or already patched.")
    else:
        content = content.replace(old_poll, new_poll, 1)
        print("Fix 3B: Poll activeGamepad check patched.")

    old_inputs = """\t\t\t// Left Stick: Movement (WASD + Analog PWM duty cycle for walking/throttling)
\t\t\tconst [lsX, lsY, lsMag] = processStick(gp.axes[0] || 0, gp.axes[1] || 0, config.deadzoneLeft);
\t\t\tconst duty = Math.round(lsMag * 10);
\t\t\tconst pulseActive = pwmTick < duty;

\t\t\tsetKey(VK.KeyW, pulseActive && lsY < -0.2);
\t\t\tsetKey(VK.KeyS, pulseActive && lsY > 0.2);
\t\t\tsetKey(VK.KeyA, pulseActive && lsX < -0.2);
\t\t\tsetKey(VK.KeyD, pulseActive && lsX > 0.2);

\t\t\t// Right Stick: Smooth Camera Look
\t\t\tconst [rsX, rsY, rsMag] = processStick(gp.axes[2] || 0, gp.axes[3] || 0, config.deadzoneRight);
\t\t\tif (rsMag > 0) {
\t\t\t\tconst rawDeltaX = applyCurve(rsX) * config.sensitivityX;
\t\t\t\tconst rawDeltaY = applyCurve(rsY) * (config.invertY ? -config.sensitivityY : config.sensitivityY);

\t\t\t\tsmoothCamDX = smoothCamDX + (rawDeltaX - smoothCamDX) * 0.45;
\t\t\t\tsmoothCamDY = smoothCamDY + (rawDeltaY - smoothCamDY) * 0.45;

\t\t\t\taccumCamDX += smoothCamDX;
\t\t\t\taccumCamDY += smoothCamDY;

\t\t\t\tconst stepX = Math.trunc(accumCamDX);
\t\t\t\tconst stepY = Math.trunc(accumCamDY);

\t\t\t\tif (stepX) { accumCamDX -= stepX; Atomics.add(w, DX, stepX); }
\t\t\t\tif (stepY) { accumCamDY -= stepY; Atomics.add(w, DY, stepY); }
\t\t\t} else {
\t\t\t\tsmoothCamDX = 0; smoothCamDY = 0;
\t\t\t}

\t\t\t// Triggers: LT = Aim / Brake, RT = Fire / Accelerate
\t\t\tif (valRT > 0.15) {
\t\t\t\tAtomics.or(w, BTN, 1);
\t\t\t\tif (pwmTick < Math.round(valRT * 10)) setKey(VK.KeyW, true);
\t\t\t} else {
\t\t\t\tAtomics.and(w, BTN, ~1);
\t\t\t}

\t\t\tif (valLT > 0.15) {
\t\t\t\tAtomics.or(w, BTN, 4);
\t\t\t\tif (pwmTick < Math.round(valLT * 10)) setKey(VK.KeyS, true);
\t\t\t} else {
\t\t\t\tAtomics.and(w, BTN, ~4);
\t\t\t}

\t\t\t// Gameplay Buttons
\t\t\tsetKey(VK.ShiftLeft, bA);
\t\t\tsetKey(VK.KeyR, bB);
\t\t\tsetKey(VK.Space, bX);
\t\t\tsetKey(VK.KeyF, bY);
\t\t\tsetKey(VK.Tab, bLB);
\t\t\tsetKey(VK.KeyQ, bRB);
\t\t\tsetKey(VK.Escape, bStart);
\t\t\tsetKey(VK.ControlLeft, bL3);
\t\t\tsetKey(VK.KeyC, bR3);

\t\t\t// D-Pad
\t\t\tsetKey(VK.ArrowUp, bUp);
\t\t\tsetKey(VK.ArrowDown, bDown);
\t\t\tsetKey(VK.ArrowLeft, bLeft);
\t\t\tsetKey(VK.ArrowRight, bRight);"""

    new_inputs = """\t\t\t// Vehicle mode toggle: Triangle (KeyF) auto-flips on car enter/exit; D-Pad Down allows manual flip
\t\t\tif (bY && !prevY) { vehicleMode = !vehicleMode; updateHudName(); }
\t\t\tprevY = bY;
\t\t\tif (bDown && !prevDown) { vehicleMode = !vehicleMode; updateHudName(); }
\t\t\tprevDown = bDown;

\t\t\t// Left Stick: Movement / Steering
\t\t\tconst [lsX, lsY, lsMag] = processStick(gp.axes[0] || 0, gp.axes[1] || 0, config.deadzoneLeft);
\t\t\tconst duty = Math.round(lsMag * 10);
\t\t\tconst pulseActive = pwmTick < duty;

\t\t\tif (vehicleMode) {
\t\t\t\t// In vehicle: Left stick X steers proportionally; Y axis does NOT press KeyW/KeyS
\t\t\t\tconst steerPulse = pwmTick < Math.round(Math.abs(lsX) * 10);
\t\t\t\tsetKey(VK.KeyA, steerPulse && lsX < -0.2);
\t\t\t\tsetKey(VK.KeyD, steerPulse && lsX > 0.2);
\t\t\t\tsetKey(VK.KeyW, false);
\t\t\t\tsetKey(VK.KeyS, false);
\t\t\t} else {
\t\t\t\t// On foot: Left stick controls WASD movement
\t\t\t\tsetKey(VK.KeyW, pulseActive && lsY < -0.2);
\t\t\t\tsetKey(VK.KeyS, pulseActive && lsY > 0.2);
\t\t\t\tsetKey(VK.KeyA, pulseActive && lsX < -0.2);
\t\t\t\tsetKey(VK.KeyD, pulseActive && lsX > 0.2);
\t\t\t}

\t\t\t// Right Stick: Smooth Camera Look
\t\t\tconst [rsX, rsY, rsMag] = processStick(gp.axes[2] || 0, gp.axes[3] || 0, config.deadzoneRight);
\t\t\tif (rsMag > 0) {
\t\t\t\tconst rawDeltaX = applyCurve(rsX) * config.sensitivityX;
\t\t\t\tconst rawDeltaY = applyCurve(rsY) * (config.invertY ? -config.sensitivityY : config.sensitivityY);

\t\t\t\tsmoothCamDX = smoothCamDX + (rawDeltaX - smoothCamDX) * 0.45;
\t\t\t\tsmoothCamDY = smoothCamDY + (rawDeltaY - smoothCamDY) * 0.45;

\t\t\t\taccumCamDX += smoothCamDX;
\t\t\t\taccumCamDY += smoothCamDY;

\t\t\t\tconst stepX = Math.trunc(accumCamDX);
\t\t\t\tconst stepY = Math.trunc(accumCamDY);

\t\t\t\tif (stepX) { accumCamDX -= stepX; Atomics.add(w, DX, stepX); }
\t\t\t\tif (stepY) { accumCamDY -= stepY; Atomics.add(w, DY, stepY); }
\t\t\t} else {
\t\t\t\tsmoothCamDX = 0; smoothCamDY = 0;
\t\t\t}

\t\t\t// Triggers & Actions: Vehicle vs Foot State Machine
\t\t\tif (vehicleMode) {
\t\t\t\t// RT: Accelerate (KeyW), NO Mouse 1 shoot
\t\t\t\tsetKey(VK.KeyW, valRT > 0.15 && pwmTick < Math.round(valRT * 10));
\t\t\t\t// LT: Brake / Reverse (KeyS), clear aim
\t\t\t\tsetKey(VK.KeyS, valLT > 0.15 && pwmTick < Math.round(valLT * 10));
\t\t\t\tAtomics.and(w, BTN, ~4);
\t\t\t\t// L1 (bLB): Drive-by shoot
\t\t\t\tif (bLB) Atomics.or(w, BTN, 1); else Atomics.and(w, BTN, ~1);
\t\t\t\t// Handbrake: R1 or Cross (bRB || bA) holds Space
\t\t\t\tsetKey(VK.Space, bRB || bA);
\t\t\t\t// Horn: L3 holds KeyE
\t\t\t\tsetKey(VK.KeyE, bL3);
\t\t\t\t// Enter/Exit Vehicle: Triangle (bY) sends KeyF
\t\t\t\tsetKey(VK.KeyF, bY);
\t\t\t} else {
\t\t\t\t// On foot: RT = Fire weapon (BTN 1), LT = Aim (BTN 4). Zero KeyW gas!
\t\t\t\tif (valRT > 0.15) Atomics.or(w, BTN, 1); else Atomics.and(w, BTN, ~1);
\t\t\t\tif (valLT > 0.15) Atomics.or(w, BTN, 4); else Atomics.and(w, BTN, ~4);
\t\t\t\tsetKey(VK.ShiftLeft, bA); // Sprint
\t\t\t\tsetKey(VK.Space, bX);     // Jump
\t\t\t\tsetKey(VK.Tab, bLB);      // Weapon Wheel
\t\t\t\tsetKey(VK.KeyQ, bRB);     // Cover
\t\t\t\tsetKey(VK.ControlLeft, bL3); // Stealth
\t\t\t\tsetKey(VK.KeyF, bY);      // Enter Vehicle (KeyF)
\t\t\t}

\t\t\t// Common buttons
\t\t\tsetKey(VK.KeyR, bB); // Reload / Circle
\t\t\tsetKey(VK.Escape, bStart); // Pause
\t\t\tsetKey(VK.KeyC, bR3); // Look Behind

\t\t\t// D-Pad
\t\t\tsetKey(VK.ArrowUp, bUp); // Phone
\t\t\tsetKey(VK.ArrowLeft, bLeft); // Radio / Weapon swap
\t\t\tsetKey(VK.ArrowRight, bRight); // Headlights"""

    if old_inputs not in content:
        print("Warning: Input mapping pattern not found or already patched.")
    else:
        content = content.replace(old_inputs, new_inputs, 1)
        print("Fix 3C: Input mapping state machine patched.")

    if not dry_run:
        TARGET.write_text(content, encoding="utf-8")
        print(f"Successfully patched {TARGET}")
    else:
        print("Dry run completed successfully.")
    return True

if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    apply_patch(dry_run=dry)
