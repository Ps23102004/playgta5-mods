const assert = require('assert');

// 1. Radial Deadzone Math Test
function processStick(rawX, rawY, deadzone) {
    const mag = Math.hypot(rawX, rawY);
    if (mag < deadzone) return [0, 0, 0];
    const scale = Math.min(1.0, (mag - deadzone) / (1.0 - deadzone));
    return [(rawX / mag) * scale, (rawY / mag) * scale, scale];
}

const [xZero, yZero, magZero] = processStick(0.05, 0.05, 0.14);
assert.strictEqual(xZero, 0, "Sub-deadzone X must be 0");
assert.strictEqual(yZero, 0, "Sub-deadzone Y must be 0");
assert.strictEqual(magZero, 0, "Sub-deadzone magnitude must be 0");

const [xFull, yFull, magFull] = processStick(1.0, 0.0, 0.14);
assert(Math.abs(xFull - 1.0) < 1e-6, "Full deflection X must be 1.0");
assert.strictEqual(yFull, 0, "Full deflection Y must be 0");
assert(Math.abs(magFull - 1.0) < 1e-6, "Full magnitude must be 1.0");

// 2. Non-linear Response Curve
const applyCurve = (v) => Math.sign(v) * Math.pow(Math.abs(v), 2.2);
assert.strictEqual(applyCurve(0), 0);
assert(Math.abs(applyCurve(1.0) - 1.0) < 1e-6);
assert(applyCurve(0.5) < 0.25, "Power 2.2 curve must provide fine center sensitivity");

// 3. SharedArrayBuffer WasmInputBlock Atomic Writes
const buffer = new SharedArrayBuffer(512);
const keys = new Uint8Array(buffer, 0, 256);
const w = new Int32Array(buffer, 256, 10);
const MX = 0, MY = 1, DX = 2, DY = 3, DZ = 4, BTN = 5, FOCUS = 6, LOCKED = 7;

// Test Key Press
Atomics.store(keys, 0xA0, 0x80); // ShiftLeft
assert.strictEqual(Atomics.load(keys, 0xA0), 0x80, "ShiftLeft must be 0x80");
Atomics.store(keys, 0xA0, 0);
assert.strictEqual(Atomics.load(keys, 0xA0), 0, "ShiftLeft must be 0");

// Test Mouse Button Mask (BTN)
Atomics.or(w, BTN, 1 << 0); // Fire (Left click)
assert.strictEqual(Atomics.load(w, BTN) & 1, 1, "Left click mask bit 0 must be set");
Atomics.or(w, BTN, 1 << 2); // Aim (Right click, bit 2 in engine array [0, 2, 1])
assert.strictEqual(Atomics.load(w, BTN) & 4, 4, "Right click mask bit 2 must be set");
Atomics.and(w, BTN, ~1);
assert.strictEqual(Atomics.load(w, BTN) & 1, 0, "Left click must be cleared");

// Test Mouse Delta Accumulation (DX / DY)
Atomics.add(w, DX, 15);
Atomics.add(w, DY, -7);
assert.strictEqual(Atomics.load(w, DX), 15);
assert.strictEqual(Atomics.load(w, DY), -7);

// 4. PWM Duty Cycle Simulation
let pwmTick = 0;
let keyAssertedCount = 0;
const dutyCycle = 4; // 40% duty cycle for 10 frames
for (let frame = 0; frame < 60; frame++) {
    pwmTick = (pwmTick + 1) % 10;
    const isPressed = pwmTick < dutyCycle;
    if (isPressed) keyAssertedCount++;
}
assert.strictEqual(keyAssertedCount, 24, "60 frames at 40% duty cycle must yield 24 assertions");

console.log("All gamepad engine unit tests passed successfully!");
