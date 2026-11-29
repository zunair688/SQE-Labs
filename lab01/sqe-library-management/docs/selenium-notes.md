# Selenium Explicit Wait Experiment

## Setup
- API artificial delay: 1 second
- Explicit wait timeout: 5 seconds
- Fixed sleep duration: 0.2 seconds

## Results

| Experiment | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 |
|---|---|---|---|---|---|
| WebDriverWait | PASS | PASS | PASS | PASS | PASS |
| sleep(0.2) | Actual result | Actual result | Actual result | Actual result | Actual result |

## Conclusion

Explicit waits are more reliable because they wait until
the expected condition is satisfied.

Fixed sleep does not guarantee that the API request
has completed before the test continues.