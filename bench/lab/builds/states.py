#!/usr/bin/env python3
"""Put up the state of one case: states.py <built lab> <family>/<case> <empty folder>

Prints one line of JSON: where to run the command of the case (cwd) and the variables it needs
(env). Works without a network, and leaves the lab as it is. Exit code 2: the case cannot be put
up offline, and the reason is on stderr.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path


class Refused(Exception):
    pass


class State:
    """A fresh copy of one workspace, and the changes that a case makes to it."""

    def __init__(self, lab, to):
        self.lab, self.to = Path(lab).resolve(), Path(to).resolve()
        self.cwd = self.to
        # Tools print less, and without colours, when an agent runs them.
        self.env = {"CLAUDECODE": "1", "AI_AGENT": "claude-code_agent",
                    "pnpm_config_update_notifier": "false"}

    def copy(self, name, libraries=True):
        """The sources are copied, the libraries are hard links (or copies, on another disk)."""
        source, self.cwd = self.lab / name, self.to / name
        if not source.is_dir():
            raise Refused(f"{name} is not in the lab: build.sh has not made it")
        skip = shutil.ignore_patterns("node_modules", "dist", "target", "test-results",
                                      "__pycache__", ".pytest_cache")
        shutil.copytree(source, self.cwd, symlinks=True, ignore=skip)
        if libraries:
            for folder in (source / "node_modules", *source.glob("packages/*/node_modules")):
                if not folder.is_dir():
                    raise Refused(f"{name} has no node_modules in the lab: build.sh has not finished")
                self.link(folder, self.cwd / folder.relative_to(source))
        return self

    def path(self, folder):
        """The programs of a folder of the lab come first."""
        self.env["PATH"] = f"{self.lab / folder}:{os.environ['PATH']}"

    def link(self, source, to):
        if subprocess.run(["cp", "-al", source, to], capture_output=True).returncode != 0:
            shutil.rmtree(to, ignore_errors=True)
            subprocess.run(["cp", "-a", source, to], check=True)
        # What tools write here must not be shared with the lab: a hard link is one file.
        for file in to.iterdir():
            if file.is_file() and not file.is_symlink():
                self.own(file)
        for cache in (".vite", ".vite-temp", ".vitest-cache", ".cache"):
            shutil.rmtree(to / cache, ignore_errors=True)

    @staticmethod
    def own(file):
        shutil.copy2(file, f"{file}.new")
        os.replace(f"{file}.new", file)

    def store(self):
        """A pnpm store for this state alone, since pnpm notes in it which folders use it."""
        store = self.to / ".tools" / "pnpm-store"
        store.parent.mkdir()
        self.link(self.lab / "store", store)
        # The files of the store are only read, but its index is written.
        for index in store.glob("v*/*.db*"):
            self.own(index)
        shutil.rmtree(store / "v11" / "projects", ignore_errors=True)
        modules = self.cwd / "node_modules" / ".modules.yaml"
        if modules.exists():
            modules.write_text(modules.read_text().replace(str(self.lab / "store"), str(store)))
        self.env["pnpm_config_store_dir"] = str(store)

    def replace(self, file, old, new, count=1):
        path = self.cwd / file
        text = path.read_text()
        if old not in text:
            raise SystemExit(f"{file} has no {old!r}")
        path.write_text(text.replace(old, new, count))

    def append(self, file, text):
        with open(self.cwd / file, "a") as out:
            out.write(text)

    def write(self, file, text):
        (self.cwd / file).parent.mkdir(parents=True, exist_ok=True)
        (self.cwd / file).write_text(text)

    def browser(self):
        """The browser that build.sh fetched, if it did. Otherwise Playwright looks where it always does."""
        if (self.lab / "browsers").is_dir():
            self.env["PLAYWRIGHT_BROWSERS_PATH"] = str(self.lab / "browsers")

    def person(self):
        """Not an agent: the tools print what a person sees."""
        self.env.update(CLAUDECODE="", AI_AGENT="")

    def blood(self):
        """Blood keeps what it knows of a workspace in the cache folder: a new one for each state."""
        self.env["XDG_CACHE_HOME"] = str(self.to / ".cache")
        self.env["BLOOD_TOOLCHAIN_AUTO"] = "0"

    def home(self, cache, name="account"):
        """A home folder of its own, with or without the usual .cache in it."""
        home = self.to / name
        (home / ".cache" if cache else home).mkdir(parents=True)
        self.env["HOME"] = str(home)


CASES = {}


def case(*names):
    def add(function):
        for name in names:
            CASES[name] = function
        return function
    return add


# --- harbour: vp test -------------------------------------------------------------------------

PORT = "packages/port/src"


@case("vptest/green-package", "vptest/green-one-file", "vptest/name-filter", "vptest/no-test-files",
      "vptest/packages-green-skipped")
def harbour(state):
    state.copy("harbour")
    state.home(cache=True)
    state.env["pnpm_config_store_dir"] = str(state.lab / "store")


@case("vptest/green-human-default")
def harbour_person(state):
    harbour(state)
    state.person()


@case("vptest/one-failure")
def short_headline(state):
    harbour(state)
    state.replace(f"{PORT}/notice.ts", "shortened(firstLine(text), 64)", "shortened(firstLine(text), 54)")


@case("vptest/one-failure-human")
def short_headline_person(state):
    short_headline(state)
    state.person()


@case("vptest/crash-in-setup", "vptest/many-failures-same-cause")
def no_cache_folder(state):
    state.copy("harbour")
    state.env["pnpm_config_store_dir"] = str(state.lab / "store")
    state.home(cache=False)


@case("vptest/syntax-error-in-source")
def syntax_error(state):
    harbour(state)
    state.append(f"{PORT}/clock.ts", "export const broken = (\n")


@case("vptest/missing-import")
def missing_import(state):
    harbour(state)
    state.replace(f"{PORT}/notice.test.ts", "./notice.ts", "./notices.ts")


@case("vptest/console-output")
def printing(state):
    harbour(state)
    state.replace(f"{PORT}/notice.ts", "export const headlineOf = (text: string): string =>",
                  "export const headlineOf = (text: string): string => {\n"
                  '  console.log("signs", text.length);\n'
                  '  console.warn("old rule");\n'
                  "  return headline(text);\n};\n\nconst headline = (text: string): string =>")


@case("vptest/console-output-human")
def printing_person(state):
    printing(state)
    state.person()


@case("vptest/console-output-failing")
def printing_failing(state):
    printing(state)
    state.replace(f"{PORT}/notice.ts", '|| "Notice"', '|| "A notice"')


@case("vptest/snapshot-failure")
def snapshot(state):
    harbour(state)
    state.write(f"{PORT}/receipt.test.ts", """\
import { expect, it } from "vite-plus/test";
import { euros, invoiceOf } from "./invoice.ts";

it("writes the receipt as it did", () => {
  const { net, tax } = invoiceOf("H-9", "Alma", [{ what: "Berth", cents: 93_330 }]);
  expect({ receipt: `net\\n${euros(net)}\\ntax\\n${euros(tax)}`, paid: null }).toMatchInlineSnapshot(`
    {
      "paid": "cash",
      "receipt": "net
    933.30
    tax
    186.66",
    }
  `);
});
""")


@case("vptest/timeout-and-unhandled")
def timeout(state):
    harbour(state)
    state.write(f"{PORT}/lamp.test.ts", """\
import { expect, it } from "vite-plus/test";

it("sees the lamp of the pier", async () => {
  await new Promise(() => {});
}, 300);

it("sends a signal and goes on", () => {
  void Promise.reject(new Error("the lamp is broken"));
  expect("SOS").toHaveLength(3);
});
""")


# --- harbour: vp lint, vp fmt, vp check, tsc -----------------------------------------------------

case("vplint/fmt-check-clean", "vplint/lint-clean", "vplint/lint-config-error", "tsc/check-clean",
     "tsc/tsc-clean")(harbour)


@case("vplint/fmt-check-bad", "vplint/fmt-write")
def badly_formatted(state):
    harbour(state)
    for name in ("callsign", "merge", "notice"):
        state.replace(f"{PORT}/{name}.ts", "\nexport const ", "\nexport   const ", count=-1)


@case("vplint/lint-errors")
def lint_errors(state):
    harbour(state)
    state.write(f"{PORT}/anchor.ts", """\
export function hold(chain: any, ship?: string) {
  if (chain == null) console.warn(ship!.length);
  const spare = 2;
  debugger;
  return chain.links;
}
""")


@case("vplint/lint-many-errors")
def lint_many_errors(state):
    harbour(state)
    line = 'const old: any = JSON.parse("[]"); if (old == 0) { console.log(old.first.name); }\n'
    for name in ("berth", "clock", "course", "queue", "shift", "tide"):
        state.append(f"{PORT}/{name}.ts", line)


@case("vplint/lint-boundary")
def lint_boundary(state):
    harbour(state)
    path = "packages/desk/src/call.tsx"
    state.write(path, 'import { serve } from "@harbour/server";\nconsole.info(serve);\n'
                + (state.cwd / path).read_text())


@case("tsc/tsc-one-error")
def one_type_error(state):
    harbour(state)
    state.replace(f"{PORT}/notice.ts", "firstLine(text), 64)", 'firstLine(text), "64")')


@case("tsc/tsc-several-files")
def renamed_function(state):
    harbour(state)
    state.replace(f"{PORT}/clock.ts", "export const lasting", "export const duration")


@case("tsc/check-several-files")
def renamed_far(state):
    harbour(state)
    state.replace(f"{PORT}/clock.ts", "export const shown", "export const written")


@case("tsc/tsc-many-errors")
def other_types(state):
    """Names become numbers, and moments become texts and dates."""
    harbour(state)
    for name in ("berth", "container", "events", "invoice", "log", "manifest", "pilot", "plan",
                 "queue", "ship", "tariff"):
        state.replace(f"{PORT}/{name}.ts", ": string;", ": number;", count=-1)
    state.replace(f"{PORT}/clock.ts", "readonly from: number; readonly to: number",
                  "readonly from: string; readonly to: string")
    state.replace(f"{PORT}/events.ts", "{ readonly at: number;", "{ readonly at: Date;")


# --- harbour: vp build -------------------------------------------------------------------------

case("build/vp-build-page")(harbour)


@case("build/vp-build-syntax-error")
def page_syntax_error(state):
    harbour(state)
    state.append("packages/desk/src/call.tsx", "export const empty = <p>;\n")


# --- harbour: just, knip, commitlint -----------------------------------------------------------

case("just/list", "just/unknown-recipe", "just/test-green", "just/fix-clean", "just/build",
     "just/check-green")(harbour)
case("just/test-one-failure")(short_headline)


@case("just/fix-changes")
def to_be_fixed(state):
    harbour(state)
    state.write(f"{PORT}/anchor.ts", "export   const links = 27\n")
    state.replace(f"{PORT}/notice.ts", "export const headlineOf = ", "export const   headlineOf = ")


@case("just/fix-errors-left")
def not_to_be_fixed(state):
    harbour(state)
    state.write(f"{PORT}/anchor.ts",
                'export const chain: any = JSON.parse("27");\nconsole.log(chain == 27);\n')


@case("just/build-fails")
def page_missing_file(state):
    harbour(state)
    path = "packages/desk/src/call.tsx"
    state.write(path, 'import { crew } from "./crew.ts";\n' + (state.cwd / path).read_text())


@case("just/check-failures")
def much_is_wrong(state):
    """The tests of the crane and the server are gone, and three files are broken."""
    short_headline(state)
    for path in ("crane/src/fake.test.ts", "server/src/serve.test.ts", "server/src/desk.test.ts",
                 "events/src/store.test.ts"):
        (state.cwd / "packages" / path).unlink()
    state.replace(f"{PORT}/merge.ts", "export const mergedPlan", "export   const mergedPlan")
    state.append(f"{PORT}/callsign.ts", "debugger;\n")
    state.append(f"{PORT}/shift.ts", "\nexport const pause = 30;\nexport type Crew = readonly string[];\n")
    state.replace("packages/server/src/main.ts", 'import { morning } from "./desk.ts";\n', "")
    state.replace("packages/server/src/main.ts",
                  "say(JSON.stringify(await Effect.runPromise(morning(gates, join(home, \"crane.log\")))));",
                  'say("Good morning");')


@case("just/knip-dead-code")
def dead_code(state):
    harbour(state)
    state.append(f"{PORT}/notice.ts", "\nexport const oldMost = 54;\n")
    state.write(f"{PORT}/anchor.ts", "export const links = 27;\n")


@case("just/commitlint-fails", "just/commit-msg-no-file")
def commit_message(state):
    harbour(state)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=state.cwd, check=True)
    state.write("message.txt", "Repaired the crane.\n")


# --- harbour: pnpm -----------------------------------------------------------------------------

case("pnpm/ls-depth0", "pnpm/run-missing-script")(harbour)


@case("pnpm/install-up-to-date")
def installed(state):
    harbour(state)
    state.store()


@case("pnpm/install-lockfile-outdated")
def lockfile_outdated(state):
    installed(state)
    state.replace("package.json", '"knip": "6.58.0"', '"knip": "6.57.0"')


@case("pnpm/install-fresh")
def no_libraries(state):
    """A clone without libraries, and a store that has them all."""
    state.copy("harbour", libraries=False)
    state.home(cache=True)
    state.store()


# --- harbour: playwright -----------------------------------------------------------------------

@case("playwright/just-e2e-green")
def harbour_browser(state):
    harbour(state)
    state.browser()


@case("playwright/just-e2e-failure")
def page_other_label(state):
    harbour_browser(state)
    state.replace("packages/desk/src/call.tsx", 'aria-label="Orders"', 'aria-label="Services"')


# --- lamps: blood ------------------------------------------------------------------------------

LOCK = """\
Lock {
  deps: [
    LockedDep {
      name: "html"
      url: "https://github.com/anomalyco/blood.git"
      version: "0.1.0"
      ref: "refs/tags/v0.0.25"
      commit: "427981f4d5a53da52eaa1f70b75170bd23c2de46"
      hash: "blake3:e81883eccacc6e33d32738ae484c0ca77c5849687976d7fe8bc678f8ce5fa0f7"
      path: "pkg/html"
    }
  ]
}
"""


@case("blood/workspace-build", "blood/workspace-check-clean", "blood/workspace-just-check",
      "blood/workspace-just-list", "blood/workspace-lint-advice", "blood/workspace-test-green")
def lamps(state):
    state.copy("lamps", libraries=False)
    state.blood()


@case("blood/workspace-check-type-error")
def gap_is_a_number(state):
    lamps(state)
    state.replace("modules/lights/text.blood", "is_gap(c: u32) -> bool", "is_gap(c: u32) -> i64")


@case("blood/workspace-test-failure")
def wrong_name(state):
    lamps(state)
    state.replace("modules/lights/light.blood", '.Isophase => "Iso"', '.Isophase => "Is"')


@case("blood/check-packages-not-fetched")
def new_package(state):
    """A colleague added a package. The lock file came with the pull, the package did not."""
    lamps(state)
    state.replace("modules/keeper/package.blood", '[Dep { name: "lights", caps: [] }]',
                  '[Dep { name: "lights", caps: [] }, Dep { name: "html", source: .Blood, caps: [] }]')
    state.write("package.lock", LOCK)
    state.env["BLOOD_PKG_CACHE"] = str(state.to / "packages")


# --- own/kiosk: npm and node -------------------------------------------------------------------

def needs_network(reason):
    def refuse(state):
        raise Refused(f"needs the network: {reason}")
    return refuse


case("npm/install-no-such-version")(needs_network("the registry says that there is no such version"))
case("npm/install-not-found")(needs_network("the registry says that there is no such package"))
case("npm/install-peer-conflict")(needs_network("the registry has the peers of react-dom"))


@case("npm/install-up-to-date", "npm/run-list", "npm/run-missing", "npm/test-green", "npm/ls",
      "node/script-ok", "node/stack-trace-enoent")
def kiosk(state, libraries=True):
    state.copy("own/kiosk", libraries)
    state.home(cache=True, name="home")
    # Without a network npm would try again and again.
    state.env.update(npm_config_prefer_offline="true", npm_config_fetch_retries="0")


@case("node/module-not-found")
def kiosk_without_libraries(state):
    kiosk(state, libraries=False)


@case("npm/ci", "npm/install-fresh-deprecated")
def kiosk_fresh(state):
    kiosk(state, libraries=False)
    npm_cache(state)


def npm_cache(state):
    """The cache of npm has all packages, so that nothing has to be fetched."""
    if not (state.lab / "npm-cache").is_dir():
        raise Refused("npm-cache is not in the lab: build.sh has not made it")
    shutil.copytree(state.lab / "npm-cache", state.to / "home" / ".npm", dirs_exist_ok=True)


@case("npm/ci-out-of-sync")
def kiosk_other_version(state):
    kiosk(state)
    npm_cache(state)
    state.replace("package.json", "2.1.3", "2.1.2")


@case("npm/test-one-failure")
def kiosk_open_late(state):
    kiosk(state)
    state.replace("src/hours.js", "hour < 18", "hour <= 22")


@case("npm/test-import-crash")
def kiosk_renamed(state):
    kiosk(state)
    state.replace("src/hours.js", "export function opensIn", "export function opens")


@case("npm/run-lint-warnings")
def kiosk_warnings(state):
    kiosk(state)
    state.write("src/later.js", "const unused = 1;\nexport function f(a) {\n  debugger;\n"
                "  if (a = 2) return;\n}\n")


@case("npm/json-bad")
def kiosk_bad_manifest(state):
    kiosk(state)
    state.write("package.json", '{ "name": \n')


@case("node/stack-trace-json")
def kiosk_bad_settings(state):
    kiosk(state)
    state.write("kiosk.json", "{ name: 1 }\n")


@case("node/throws-deep")
def kiosk_deep(state):
    kiosk(state)
    state.write("src/deep.js", 'function a(n) { if (n === 0) throw new TypeError("the end of it", '
                '{ cause: new Error("because") }); return a(n - 1); }\n'
                'function b() { return a(12); }\nconsole.log("start");\nb();\n')


# --- own/play: playwright ----------------------------------------------------------------------

@case("playwright/green", "playwright/list", "playwright/no-tests")
def play(state):
    state.copy("own/play")
    state.browser()


@case("playwright/browser-does-not-start")
def play_without_system_libraries(state):
    """Only on a machine that lacks the system libraries of the browser."""
    play(state)
    state.env["LD_LIBRARY_PATH"] = ""


@case("playwright/one-failure")
def play_two_mugs(state):
    play(state)
    state.replace("shop.e2e.ts", "1 in the cart'\"", "2 in the cart'\"")


@case("playwright/failure-line-reporter")
def play_cups(state):
    play(state)
    state.replace("shop.e2e.ts", '"Mugs")', '"Cups")')


@case("playwright/flaky-retry")
def play_flaky(state):
    play(state)
    state.replace("shop.e2e.ts", 'await expect(page).toHaveTitle("Shop");',
                  "expect(test.info().retry).toBe(1);")


@case("playwright/all-fail-navigation")
def play_no_server(state):
    play(state)
    state.replace("shop.e2e.ts", "await page.setContent(page1);",
                  'await page.goto("http://127.0.0.1:9/");')


# --- own/meter: cargo --------------------------------------------------------------------------

@case("cargo/build-ok", "cargo/test-green", "cargo/run")
def meter(state):
    state.copy("own/meter", libraries=False)


@case("cargo/test-failure")
def meter_wrong_mean(state):
    meter(state)
    state.replace("src/lib.rs", "values.len() as f64", "(values.len() + 1) as f64")


@case("cargo/test-panic")
def meter_panic(state):
    meter(state)
    state.replace("src/lib.rs", "return None;", "return Some(values[0]);")


@case("cargo/build-errors")
def meter_errors(state):
    meter(state)
    state.replace("src/lib.rs", "return None;", "return 0;")
    state.replace("src/lib.rs", "line.trim().parse()", "lines.trim().parse()")


@case("cargo/build-warnings")
def meter_warnings(state):
    meter(state)
    state.append("src/lib.rs", "fn unused_one(a: i32) -> i32 { let b = 2; a }\nuse std::fs;\n")


@case("cargo/check-borrow")
def meter_borrow(state):
    meter(state)
    state.append("src/lib.rs", "pub fn grow(v: &Vec<i32>) { v.push(1); }\n"
                 "pub fn gone() -> usize { let s = String::new(); drop(s); s.len() }\n")


@case("cargo/clippy")
def meter_clippy(state):
    meter(state)
    state.append("src/lib.rs", "pub fn all(v: Vec<i32>) -> bool { if v.len() == 0 { return true; } "
                 "let mut n = 0; for i in 0..v.len() { n += v[i]; } return n == 0; }\n")


# --- own/bakery: pytest ------------------------------------------------------------------------

@case("pytest/green", "pytest/green-q", "pytest/none-selected")
def bakery(state):
    state.copy("own/bakery", libraries=False)
    if (state.lab / "venv").is_dir():
        state.path("venv/bin")


@case("pytest/failures")
def bakery_wet(state):
    bakery(state)
    state.replace("bakery.py", "1 + water", "1.5 + water")


@case("pytest/collection-error")
def bakery_renamed(state):
    bakery(state)
    state.replace("bakery.py", "\ndef loaves", "\ndef loafs")


@case("pytest/warnings")
def bakery_old(state):
    bakery(state)
    state.write("tests/test_old.py", "from bakery import old_name\ndef test_old():\n"
                "    assert old_name(100) > 0\n")


@case("pytest/fixture-error-and-output")
def bakery_scale(state):
    bakery(state)
    state.replace("tests/test_bakery.py", "    return 1000",
                  '    print("weighing")\n    raise OSError("the scale is off")')


@case("pytest/traceback-python")
def bakery_program(state):
    bakery(state)
    state.write("bakery_main.py", "from bakery import loaves\n\ndef main():\n"
                "    print(loaves(1000))\n    print(loaves(-5))\n\nmain()\n")


# --- own/tally: blood --------------------------------------------------------------------------

TALLY = "src/tally.blood"
MOVED = ("fn twice(move v: Vec<i64>) -> i64 { eat(move v); eat(move v); 1 }\n"
         "fn eat(move v: Vec<i64>) {}\n")


@case("blood/check-clean", "blood/test-green", "blood/test-no-match", "blood/test-list",
      "blood/test-filter", "blood/build-ok", "blood/run-ok", "blood/unknown-verb")
def tally(state):
    state.copy("own/tally", libraries=False)
    state.blood()


@case("blood/check-unbound-name")
def tally_unbound(state):
    tally(state)
    state.replace(TALLY, "share(1, 4)", "shares(1, 4)")


@case("blood/check-type-error", "blood/test-refused-does-not-compile")
def tally_type(state):
    tally(state)
    state.replace(TALLY, "lines: lines }", 'lines: "many" }')


@case("blood/check-ownership-error")
def tally_moved(state):
    tally(state)
    state.append(TALLY, MOVED)


@case("blood/check-several-errors")
def tally_errors(state):
    tally_type(state)
    state.replace(TALLY, "part * 100", "part * true")
    state.append(TALLY, MOVED)


@case("blood/test-one-failure")
def tally_share(state):
    tally(state)
    state.replace(TALLY, "part * 100", "part * 10")


@case("blood/test-several-failures")
def tally_counts(state):
    tally_share(state)
    state.replace(TALLY, "words + 1", "words + 2")
    state.replace(TALLY, "lines + 1", "lines + 3")


@case("blood/test-trap-division")
def tally_trap(state):
    tally(state)
    state.append(TALLY, 'test "a share of nothing" { assert share(1, 0) == 0 }\n')


@case("blood/build-fails")
def tally_field(state):
    tally(state)
    state.replace("src/main.blood", 'count("a b c").words', 'count("a b c").wrods')


@case("blood/lint-findings", "blood/lint-fix", "blood/lint-dead")
def tally_lint(state):
    tally(state)
    state.append(TALLY, "fn unused(flag: bool) -> i64 { if flag == true { return 2 }; 3 }\n"
                 "pub fn first(v: Vec<i64>) -> i64 { let w = v.clone(); while true { break }; w[0] }\n"
                 "pub struct Pair { a: i64, b: i64 }\n")


@case("blood/syntax-error")
def tally_syntax(state):
    tally(state)
    state.append(TALLY, "pub fn broken( { }\n")


# --- ps and docker: an empty folder ------------------------------------------------------------

@case("ps/children", "ps/no-such")
def empty(state):
    state.cwd = state.to / "own"
    state.cwd.mkdir()


@case("docker/absent")
def no_docker(state):
    if shutil.which("docker"):
        raise Refused("this machine has docker")
    empty(state)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    lab, name, to = sys.argv[1:]
    if os.path.isdir(to) and os.listdir(to):
        sys.exit(f"{to} is not empty")
    os.makedirs(to, exist_ok=True)
    state = State(lab, to)
    try:
        if name not in CASES:
            raise Refused(f"no state for {name}")
        CASES[name](state)
    except Refused as reason:
        print(reason, file=sys.stderr)
        sys.exit(2)
    print(json.dumps({"cwd": str(state.cwd), "env": state.env}))


if __name__ == "__main__":
    main()
