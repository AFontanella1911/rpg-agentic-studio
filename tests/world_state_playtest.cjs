// Optional 012 browser check. Serve synthetic events from memory on a disposable MZ copy.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const [root, playwright, chrome, scenario] = process.argv.slice(2);
const scenarios = ["direct", "decline", "early", "old", "oldA", "oldB", "oldAB", "fault"];
if (!scenarios.includes(scenario)) {
    console.error("Expected MZ copy, playwright-core path, Chrome executable and one of", scenarios);
    process.exit(2);
}
const { chromium } = require(path.resolve(playwright));

const command = (code, ...parameters) => ({ code, parameters, indent: 0 });
const nested = list => [...list, command(0)].map(c => ({ ...c, indent: c.indent + 1 }));
function branch(condition, yes, no = []) {
    const list = [command(111, ...condition), ...nested(yes)];
    if (no.length) list.push(command(411), ...nested(no));
    return [...list, command(412)];
}
const say = text => [command(101, "", 0, 0, 2, ""), command(401, text)];
const finish = text => [...say(text), command(115)];
const status = n => [1, 12, 0, n, 0];
const setStatus = n => command(122, 12, 12, 0, 0, n);
const knows = [0, 12, 0];
function offer(legacy) {
    return [
        command(102, ["Accept", "Decline", "Leave"], 2, 0, 2, 0),
        command(402, 0, "Accept"),
        ...nested([legacy ? command(123, "A", 0) : setStatus(2), ...say("Accepted")]),
        command(402, 1, "Decline"),
        ...nested([legacy ? command(123, "B", 0) : setStatus(1), ...say("Declined")]),
        command(402, 2, "Leave"), ...nested(say("Later")), command(404)
    ];
}
// One-time read of the legacy event on either map. Acceptance has page priority.
const migrate = branch([0, 13, 1], [
    ...branch([12, "$gameSelfSwitches.value([1,1,'A'])"], [setStatus(2)],
        branch([12, "$gameSelfSwitches.value([1,1,'B'])"], [setStatus(1)])),
    command(121, 13, 13, 0)
]);
function keeper(fault) {
    return [
        command(117, 1),
        ...branch(status(3), finish("Already delivered")),
        ...branch(status(2), branch(knows,
            [setStatus(3), ...finish("Report received")], finish(fault ? "Already delivered" : "Any news?"))),
        ...branch(status(1), say("Reconsider?"), say("Find the parcel?")),
        ...offer(false)
    ];
}
const witness = [
    command(117, 1),
    ...branch(status(3), finish("The keeper knows")),
    ...branch(knows, finish("Same clue")),
    command(121, 12, 12, 0),
    ...branch(status(2), finish("Your parcel went north")),
    ...branch(status(1), finish("Even so, it went north")),
    ...say("A parcel went north")
];

function event(id, x, y, commands) {
    const page = {
        conditions: {}, image: {tileId: 0, characterName: "People1", characterIndex: id - 1, direction: 2, pattern: 1},
        list: [...commands, command(0)], moveType: 0, moveSpeed: 3, moveFrequency: 3,
        directionFix: true, priorityType: 1, walkAnime: true, through: false, trigger: 0
    };
    return {id, x, y, name: "Fixture " + id, note: "", pages: [page]};
}

function fixture(legacy, fault) {
    const read = name => JSON.parse(fs.readFileSync(path.join(root, "data", name + ".json"), "utf8"));
    const system = read("System");
    if (!legacy) system.versionId++;
    const data = {
        System: system,
        MapInfos: [null, ...[1, 2].map(id => ({id, name: "Test " + id, order: id, parentId: 0}))],
        CommonEvents: [null, {id: 1, trigger: 0, switchId: 1, name: "Migrate", list: [...migrate, command(0)]}]
    };
    for (const id of [1, 2]) {
        const map = read("Map001");
        const talk = legacy ? offer(true) : id === 1 ? keeper(fault) : witness;
        map.events = [null, event(1, 8, 5, talk),
            event(2, 9, 6, [command(201, 0, 3-id, 8, 6, 8, 0)]),
            event(3, 7, 6, say("Clock running"))];
        data["Map00" + id] = map;
    }
    return data;
}

async function run(browser, name) {
    const page = await browser.newPage({viewport: {width: 816, height: 624}});
    const legacy = name.startsWith("old");
    let data = fixture(legacy, name === "fault");
    const errors = [];
    const inputs = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.route("**/*", async route => {
        const url = new URL(route.request().url());
        if (url.hostname !== "127.0.0.1") return route.abort();
        const file = decodeURIComponent(url.pathname);
        const match = file.match(/^\/data\/(\w+)\.json$/);
        if (match && data[match[1]]) return route.fulfill({ json: data[match[1]] });
        const target = path.resolve(root, "." + file);
        if (!target.startsWith(path.resolve(root) + path.sep) || !fs.existsSync(target)) return route.abort();
        await route.fulfill({ path: target });
    });
    page.setDefaultTimeout(18000);
    const wait = condition => page.waitForFunction(condition);
    const key = async k => {
        inputs.push(k);
        const frame = await page.evaluate(() => Graphics.frameCount);
        await page.keyboard.down(k);
        await wait("Graphics.frameCount >= " + (frame + 3));
        await page.keyboard.up(k);
        await wait(() => !Input._latestButton);
    };
    const ready = () => wait(() => SceneManager._scene instanceof Scene_Map &&
        SceneManager._scene.isActive() && $gameMap.mapId() > 0 && !$gamePlayer.isTransferring() &&
        !SceneManager._scene._fadeDuration && $gamePlayer.canMove() &&
        !$gamePlayer.isMoving() && !$gameMap.isEventRunning());
    const menu = symbol => wait("typeof SceneManager !== 'undefined' && SceneManager._scene?._commandWindow?.isOpenAndActive() && " +
        "SceneManager._scene._commandWindow.currentSymbol()==='" + symbol + "'");
    const slot = type => wait("SceneManager._scene instanceof Scene_" + type +
        " && SceneManager._scene._listWindow.isOpenAndActive() && !SceneManager._scene._fadeDuration");
    async function observe(expected) {
        const actual = await page.evaluate(() => ({
            map: $gameMap.mapId(), x: $gamePlayer.x, y: $gamePlayer.y,
            state: $gameVariables.value(12), clue: $gameSwitches.value(12),
            text: $gameMessage.allText(), migrated: $gameSwitches.value(13),
            A: $gameSelfSwitches.value([1,1,"A"]), B: $gameSelfSwitches.value([1,1,"B"])
        }));
        console.log(JSON.stringify({name, inputs: inputs.splice(0), actual, expected}));
        for (const [field, value] of Object.entries(expected)) {
            assert.equal(actual[field], value, name + " " + field + " expected " + value + " observed " + actual[field]);
        }
    }
    async function transfer(map) {
        await ready();
        await key("ArrowRight");
        await key("Enter");
        await wait("$gameMap.mapId()===" + map);
        await ready();
        await observe({map, x:8, y:6});
    }
    const paused = () => wait(() => {
        const msg = SceneManager._scene._messageWindow;
        return msg.pause && !msg._waitCount;
    });
    async function message(text, state, clue, direction="ArrowUp") {
        await ready();
        await key(direction);
        await key("Enter");
        await paused();
        await observe({text, state, clue});
        await key("Enter");
        await ready();
    }
    async function choose(index, text, state, clue=false) {
        await ready();
        await key("ArrowUp");
        await key("Enter");
        if (text) {
            await paused();
            await observe({text});
            await key("Enter");
        }
        await wait(() => SceneManager._scene._choiceListWindow.isOpenAndActive());
        for (let i=0; i<index; i++) await key("ArrowDown");
        await key("Enter");
        await paused();
        await observe({text:["Accepted","Declined","Later"][index], state, clue});
        await key("Enter");
        await ready();
    }
    async function reload() {
        await key("Escape");
        await wait(() => SceneManager._scene instanceof Scene_Menu && SceneManager._scene._commandWindow.isOpenAndActive());
        for (let i=0; i<10; i++) {
            if (await page.evaluate(() => SceneManager._scene._commandWindow.currentSymbol()==="save")) break;
            await key("ArrowDown");
        }
        await menu("save");
        await key("Enter");
        await slot("Save");
        await page.waitForTimeout(500);
        await key("Enter");
        await wait(() => SceneManager._scene instanceof Scene_Menu);
        data = fixture(false, false);
        await page.reload();
        await menu("continue");
        await key("Enter");
        await slot("Load");
        await page.waitForTimeout(500);
        await key("Enter");
        await ready();
    }
    try {
        await page.goto("http://127.0.0.1/index.html");
        await wait(() => typeof SceneManager !== "undefined" && SceneManager._scene instanceof Scene_Title);
        await menu("newGame");
        await key("Enter");
        await ready();
        await observe({map:1, state:0, clue:false});
        if (legacy) {
            const a = name.includes("A"), b = name.includes("B");
            if (b) await choose(1, null, 0);
            if (a) await choose(0, null, 0);
            await transfer(2);
            await observe({A:a, B:b});
            await reload();
            await observe({map:2, migrated:false, A:a, B:b});
            await message(a ? "Your parcel went north" : b ? "Even so, it went north" : "A parcel went north",
                          a ? 2 : b ? 1 : 0, true);
            await observe({migrated:true});
        } else {
            if (name === "early") {
                await transfer(2);
                await message("A parcel went north", 0, true);
                await reload();
                await message("Same clue", 0, true);
                await transfer(1);
                await choose(1, "Find the parcel?", 1, true);
                await transfer(2);
                await message("Same clue", 1, true);
                await transfer(1);
                await choose(0, "Reconsider?", 2, true);
                await reload();
            } else {
                if (name === "decline") {
                    await choose(2, "Find the parcel?", 0);
                    await choose(1, "Find the parcel?", 1);
                    await transfer(2);
                    await message("Even so, it went north", 1, true);
                    await transfer(1);
                    await choose(1, "Reconsider?", 1, true);
                    await transfer(2);
                    await transfer(1);
                    await choose(0, "Reconsider?", 2, true);
                } else {
                    await choose(0, "Find the parcel?", 2);
                    await message("Any news?", 2, false);
                    await transfer(2);
                    await message("Your parcel went north", 2, true);
                    await transfer(1);
                }
            }
            await message("Report received", 3, true);
            await reload();
            await message("Already delivered", 3, true);
            await transfer(2);
            await message("The keeper knows", 3, true);
            await message("Clock running", 3, true, "ArrowLeft");
            await key("ArrowDown");
            await ready();
            await observe({map:2, y:7, state:3});
        }
        assert.deepEqual(errors, []);
        console.log("PASS", name);
    } catch (error) {
        console.error(name, error.message, errors, inputs, await page.evaluate(() => [
            SceneManager._scene.constructor.name, $gameMessage?.allText(),
            SceneManager._scene._listWindow?.index(), SceneManager._scene._commandWindow?.currentSymbol()
        ]));
        throw error;
    } finally {
        await page.close();
    }
}

(async () => {
    const browser = await chromium.launch({executablePath: chrome, args:["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]});
    try {
        await run(browser, scenario);
    } finally {
        await browser.close();
    }
})().catch(error => {process.exitCode = error.name === "AssertionError" ? 1 : 2;});
