# Test harness by stack

Load the section matching the stack detected in `01-environment.md` or `../_shared/stack-detection.md`. **Use what the repository already uses** — introducing a new test framework as a side effect of characterizing legacy code is its own larger change and becomes the thing reviewers argue about.

## First: find the existing convention

Before choosing anything, establish what the build already pulls in and inspect a recent test file:

```bash
# What test framework does the build actually pull in?
git grep -niE "junit|testng|xunit|nunit|pytest|unittest|jest|vitest|mocha|rspec|minitest|phpunit|pest|testify|criterion|exunit|pgtap|tsqlt" \
  -- pom.xml 'build.gradle*' package.json '*.csproj' pyproject.toml 'requirements*.txt' Gemfile composer.json go.mod Cargo.toml mix.exs 2>/dev/null | head -20

# Locate existing test files and the most recently modified ones
git ls-files '*test*' '*spec*' '*_test.*' | head -20
git log -n 5 --name-only --pretty=format: -- '*test*' '*spec*' '*_test.*' | grep -v '^$' | head -5
```

Read one recent test file before writing yours. Match its naming, fixture setup, assertion style, and fake/stub approach.

---

## Determinism & Scrubber Checklist

Snapshots and golden files that flake get deleted. Before committing any characterization baseline, verify every item below:

- [ ] **Clock & timezone frozen:** Inject a fixed UTC clock (`freezegun`, `Clock.fixed`, `vi.useFakeTimers`, `Timecop`, `Carbon::setTestNow`) and set `TZ=UTC` so date boundaries and DST never drift.
- [ ] **RNG seeded:** Pass an explicit fixed seed (or deterministic fake generator) for any random IDs, sampling, jitter, or tie-breaking.
- [ ] **Volatile values scrubbed:** Replace generated UUIDs/ULIDs, request IDs, timestamps, ephemeral ports, and DB auto-increment IDs with deterministic indexed placeholders (`<UUID-1>`, `<TS>`, `<PORT>`, `<ID-1>`) before comparing against the golden file.
- [ ] **Canonical ordering & locale:** Sort JSON object keys (`sort_keys=True` / canonical serializer), sort unstable set/map outputs, add explicit `ORDER BY` to every SQL snapshot query, normalize `\r\n` -> `\n`, and pin locale (`LC_ALL=C` / `en_US.UTF-8`).
- [ ] **Auto-update disabled in CI:** Confirm snapshot update flags (`-u`, `--snapshot-update`, `INSTA_UPDATE=always`, `-update`) are **off** in CI so regressions fail loudly instead of rewriting the baseline.

---

## Approval / snapshot testing

Write the scrubbed output to a file, eyeball it once for catastrophe, and commit it as the baseline. Hand-rolling a file diff is often cleaner than adding a new dependency.

| Stack | Library / Pattern | Notes |
|---|---|---|
| JVM | ApprovalTests, JsonUnit, or hand-rolled file compare | Hand-rolled is clear and dependency-free |
| .NET | Verify, ApprovalTests.Net | Verify includes built-in GUID/DateTime scrubbers |
| Node / TS | Jest / Vitest `toMatchSnapshot()` / `toMatchFileSnapshot()` | Verify `--updateSnapshot` is never set in CI |
| Python | `pytest` + `syrupy`, or hand-rolled golden JSON diff | `json.dumps(..., sort_keys=True, indent=2)` |
| Go | Golden files with `-update` flag in `testdata/` | Idiomatic; zero dependencies |
| Rust | `insta` (`cargo insta review`) | Supports redactions for timestamps/UUIDs |
| Ruby | `approvals` gem, or RSpec fixture diff | Freeze time with `ActiveSupport::Testing::TimeHelpers` |
| Elixir | Hand-rolled ExUnit fixture diff | Tests live in `*_test.exs`; deterministic term formatting |
| PHP | PHPUnit / Pest (`spatie/phpunit-snapshot-assertions`) | Hand-rolled `assertJsonStringEqualsJsonFile` needs no extra pkg |
| SQL | pgTAP / tSQLt / dbt test or sorted CSV golden export | Always enforce deterministic `ORDER BY` + rolled-back tx |

---

## Substituting dependencies at the seam

**Prefer hand-written fakes over interaction mocks.** A mock asserts *how* internals are called (breaking during pure refactors); a fake supplies *behavior* so internals can be reshaped freely.

| Stack | Common approach |
|---|---|
| JVM | Constructor injection + hand-written fakes; Mockito only if already used |
| .NET | Interface + DI + hand-written fakes; Moq / NSubstitute if present |
| Node / TS | Dependency injection / module fakes; `msw` or `nock` for HTTP |
| Python | Function/constructor args + fakes; `monkeypatch`, `responses` / `respx` |
| Go | Small interfaces + hand-written fakes; `httptest` |
| Rust | Trait objects / generics + fakes; `mockall` only if already present |
| Ruby | Injectable collaborators + fakes; `webmock` / `vcr` for HTTP |
| Elixir | Pass fake module/function as argument; `Mox` only if already present |
| PHP | Interface + constructor DI fakes; `Http::fake()` (Laravel) / Guzzle `MockHandler` |
| SQL | Temporary tables / CTE fixture inputs inside a transaction rolled back after assertion |

---

## Testing at a coarse boundary

When no internal seam exists, characterize from outside the component with zero production edits:

**HTTP / service boundary** — replay realistic sanitized requests and snapshot status + scrubbed body:

| Stack | Tooling |
|---|---|
| JVM | Spring `MockMvc`, WireMock, MockWebServer, RestAssured |
| .NET | `WebApplicationFactory`, WireMock.Net |
| Node / TS | `supertest`, `msw`, `nock` |
| Python | `pytest` + FastAPI/Flask `TestClient`, `responses` / `requests-mock` |
| Go | `httptest.Server`, `httptest.NewRecorder` |
| Rust | `axum-test` / `tower::ServiceExt`, `wiremock` |
| Ruby | RSpec request specs (`rack-test`), `webmock`, `vcr` |
| Elixir | `Phoenix.ConnTest`, `Plug.Test`, `Bypass` |
| PHP | PHPUnit + Symfony `WebTestCase` / Laravel `$this->getJson()`, Guzzle `MockHandler` |
| SQL | Stored-proc / view harness (`pgTAP`, `tSQLt`, or `psql -v ON_ERROR_STOP=1` inside `BEGIN; ... ROLLBACK;` diffing sorted query output) |

**Process / CLI boundary** — invoke the binary with fixed env (`TZ=UTC`, `LC_ALL=C`), capture stdout, stderr, and exit code, scrub volatile values, and snapshot all three.

**Database state** — seed known rows, run the unit of work, query sorted rows from affected tables, snapshot the result, and roll back (or use existing Testcontainers if already configured).

---

## Verifying the test can fail & confirming coverage

Every stack follows Step 5 of the skill: mutate a condition or constant at the change site on a disposable local copy, confirm the characterization test fails, then revert. Do not introduce a mutation framework (PIT, Stryker, `mutmut`, `cargo-mutants`) just for one characterization pass.

| Stack | Coverage tool |
|---|---|
| JVM | JaCoCo |
| .NET | `coverlet` |
| Node / TS | `c8`, `v8` / `istanbul` in Jest/Vitest |
| Python | `coverage.py` / `pytest-cov` |
| Go | `go test -cover -coverprofile` |
| Rust | `cargo-llvm-cov` |
| Ruby | `SimpleCov` |
| Elixir | `mix test --cover` |
| PHP | PHPUnit `--coverage-text` (Xdebug / PCOV) |
| SQL | Execution-path branch probes (seed inputs hitting each `CASE` / `WHERE` branch; verify row counts) |

If no coverage tool is available, a temporary `throw`/`panic`/`RAISE EXCEPTION` at the change site proves reachability just as reliably.
