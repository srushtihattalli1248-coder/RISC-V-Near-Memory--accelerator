
#include <stdint.h>

// =========================================
// Accelerator memory-mapped registers
// =========================================

#define ACCEL_START   (*(volatile uint32_t *)0x10000000)
#define ACCEL_STATUS  (*(volatile uint32_t *)0x10000004)
#define ACCEL_RESULT  (*(volatile uint32_t *)0x10000008)
#define ACCEL_PEAK    (*(volatile uint32_t *)0x1000000C)
#define ACCEL_UPPER   (*(volatile uint32_t *)0x10000010)

// =========================================
// CPU-accessible vibration sample memory
// =========================================

#define SAMPLE_BASE ((volatile uint32_t *)0x10000100)

#define NUM_SAMPLES 256

// =========================================
// Result storage
// =========================================

volatile uint32_t result_low;
volatile uint32_t result_high;
volatile uint32_t peak_value;
volatile uint32_t status;

volatile uint32_t test_pass;

// =========================================
// Main program
// =========================================

int main(void)
{
    uint32_t i;

    // Step 1: Load 256 vibration samples into BRAM
    //
    // Test dataset:
    // sample[0]   = 0
    // sample[1]   = 1
    // ...
    // sample[255] = 255

    for (i = 0; i < NUM_SAMPLES; i++)
    {
        SAMPLE_BASE[i] = i;
    }

    // Step 2: Start accelerator

    ACCEL_START = 1;

    // Step 3: Wait for accelerator completion

    while ((ACCEL_STATUS & 1U) == 0U)
    {
    }

    // Step 4: Read accelerator results

    status = ACCEL_STATUS;

    result_low = ACCEL_RESULT;

    result_high = ACCEL_UPPER;

    peak_value = ACCEL_PEAK;

    // Step 5: Verify results
    //
    // Sum of squares:
    // 0^2 + 1^2 + ... + 255^2
    // = 5,559,680
    //
    // Peak absolute amplitude = 255

    if ((result_low == 5559680U) &&
        (result_high == 0U) &&
        (peak_value == 255U) &&
        ((status & 1U) != 0U))
    {
        test_pass = 1U;
    }
    else
    {
        test_pass = 0U;
    }

    // Stop here
    while (1)
    {
    }

    return 0;
}
