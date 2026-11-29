# Selenium Explicit Wait Experiment

## Setup

- API artificial delay: 1 second
- Explicit wait timeout: 5 seconds
- Fixed sleep duration: 0.2 seconds
- Number of iterations: 5

## Results

| Experiment | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 |
|---|---|---|---|---|---|
| WebDriverWait | PASS | PASS | PASS | PASS | PASS |
| sleep(0.2) | FAIL | FAIL | FAIL | FAIL | FAIL |

## Observations

### Explicit Wait

The explicit wait experiment passed all 5 iterations.

WebDriverWait waited until the available copies were updated to 4 before continuing.

### Fixed Sleep

The fixed sleep experiment showed FAIL in all 5 iterations.

After waiting only 0.2 seconds, the updated copies were not yet displayed.

The test passed because it was designed to detect at least one failure from the fixed sleep approach.

## Conclusion

Explicit waits are more reliable because they wait until the expected condition is satisfied.

Fixed sleep is unreliable because it waits for a fixed amount of time without checking whether the operation has completed.

Therefore, WebDriverWait is preferred for Selenium UI automation.

## Test Execution

- Explicit wait test: 1 passed
- Fixed sleep experiment test: 1 passed
- Explicit wait observations: 5/5 PASS
- Fixed sleep observations: 5/5 FAIL