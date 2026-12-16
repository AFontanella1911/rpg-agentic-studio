// Internal entry point. The launcher validates all steps before starting Node.
const fs = require("node:fs");
const path = require("node:path");
const [root, core, chrome, output] = process.argv.slice(2);
const steps = JSON.parse(fs.readFileSync(0, "utf8"));
const report = {step: 0, expected: "new game", observed: null, reason: "matched"};
let browser, page, problem;
const origin = "http://127.0.0.1";

async function serve(route) {
    try {
        const url = new URL(route.request().url());
        if (url.origin !== origin) return route.abort();
        const file = path.resolve(root, "." + decodeURIComponent(url.pathname));
        if (!file.startsWith(root + path.sep) || !fs.statSync(file).isFile()) return route.abort();
        await route.fulfill({path: file});
    } catch {
        await route.abort().catch(() => {});
    }
}

// Executed in the page. Only inspect MZ state, including the native input latch.
function observe(id) {
    const scene = globalThis.SceneManager?._scene;
    const state = {scene: scene?.constructor.name, frame: globalThis.Graphics?.frameCount,
        key: globalThis.Input?._latestButton, phase: "busy"};
    if (!scene?.isActive() || scene._fadeDuration || SceneManager.isSceneChanging()) return state;
    if (scene instanceof Scene_Title && scene._commandWindow?.isOpenAndActive()) {
        state.phase = scene._commandWindow.currentSymbol();
    }
    if (!(scene instanceof Scene_Map) || !$gamePlayer || !$gameMap) return state;
    state.tile = [$gameMap.mapId(), $gamePlayer.x, $gamePlayer.y];
    if (id) {
        if (id < $dataSystem.switches.length) state.switch = [id, $gameSwitches.value(id)];
        if (id < $dataSystem.variables.length) state.variable = [id, $gameVariables.value(id)];
    }
    if ($gamePlayer.isTransferring() || $gamePlayer.isMoving()) return state;
    const msg = scene._messageWindow;
    const choices = scene._choiceListWindow;
    if (choices?.isOpenAndActive()) {
        state.phase = "choice";
        state.choice = $gameMessage.choices();
        state.index = choices.index();
    } else if (msg?.pause && !msg._waitCount && msg.isOpen()) {
        state.phase = "message";
        state.message = $gameMessage.allText();
    } else if ($gameMap.mapId() && !$gameMap.isEventRunning() && !$gameMessage.isBusy() &&
               $gamePlayer.canMove() && !msg?.isClosing()) {
        state.phase = "map";
    }
    return state;
}

let deadline;
const limit = () => { deadline = Date.now() + 18000; };
async function wait(condition, id) {
    while (Date.now() < deadline) {
        if (problem) throw problem;
        const state = await page.evaluate(observe, id);
        report.observed = state;
        if (condition(state)) return state;
        await page.waitForTimeout(12);
    }
    throw Error("timeout waiting for game state");
}
const ready = (phase, id) => wait(s => !s.key && (phase ? s.phase === phase :
    ["message", "choice", "map"].includes(s.phase)), id);

async function key(button) {
    const frame = await page.evaluate(() => Graphics.frameCount);
    await page.keyboard.down(button);
    try {
        await wait(s => s.frame >= frame + 3);
    } finally {
        await page.keyboard.up(button);
    }
    await wait(s => !s.key && s.frame > frame + 3);
}

function mismatch(observed) {
    report.observed = observed;
    const error = Error("mismatch");
    error.mismatch = true;
    throw error;
}

async function step(action) {
    const [type, value] = Object.entries(action)[0];
    if (type === "move") {
        await ready("map");
        await key("Arrow" + value[0].toUpperCase() + value.slice(1));
    } else if (type === "confirm" || type === "cancel") {
        await ready();
        await key(type === "confirm" ? "Enter" : "Escape");
    } else if (type === "choice") {
        const state = await ready("choice");
        const index = state.choice.indexOf(value);
        if (index < 0 || state.choice.lastIndexOf(value) !== index) mismatch(state);
        if (state.index < 0) throw Error("no selected choice");
        const delta = Math.sign(index - state.index);
        for (let i = state.index; i !== index; i += delta) {
            await key(delta > 0 ? "ArrowDown" : "ArrowUp");
            await wait(s => s.phase === "choice" && s.index === i + delta);
        }
        await key("Enter");
    } else {
        const id = ["switch", "variable"].includes(type) ? value[0] : undefined;
        const state = await ready(type === "tile" ? "map" : type === "message" ? "message" : null, id);
        if (state[type] === undefined) throw Error("unavailable " + type + " ID");
        if (JSON.stringify(value) !== JSON.stringify(state[type])) mismatch(state);
    }
}

async function run() {
    const {chromium} = require(core);
    browser = await chromium.launch({executablePath: chrome, timeout: 20000,
        args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]});
    page = await browser.newPage({serviceWorkers: "block", viewport: {width: 816, height: 624}});
    page.on("pageerror", e => { problem = e; });
    await page.route("**/*", serve);
    await page.goto(origin + "/index.html", {timeout: 18000});
    limit();
    await ready("newGame");
    await key("Enter");
    await ready("map");
    for (const [i, action] of steps.entries()) {
        report.step = i + 1;
        report.expected = action;
        limit();
        await step(action);
    }
    await ready();
}

(async () => {
    try {
        await run();
    } catch (error) {
        process.exitCode = error.mismatch ? 1 : 2;
        report.reason = error.message.slice(0, 300);
        if (page) await page.screenshot({path: path.join(output, "failure.png"), timeout: 3000}).catch(() => {});
    } finally {
        if (browser) await browser.close();
        console.log(JSON.stringify(report));
    }
})();
