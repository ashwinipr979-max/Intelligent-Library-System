#define _WIN32_WINNT 0x0600
#define PSAPI_VERSION 1

#include <windows.h>
#include <tlhelp32.h>
#include <psapi.h>
#include <stdio.h>

#define MIB (1024.0 * 1024.0)

void report(void)
{
    SYSTEM_INFO si;
    MEMORYSTATUSEX ms = {0};
    PERFORMANCE_INFORMATION pi = {0};
    PROCESSENTRY32 pe = {0};

    HANDLE snap;
    unsigned long total = 0, measured = 0;
    DWORD end_error = ERROR_SUCCESS;

    GetSystemInfo(&si);

    ms.dwLength = sizeof(ms);

    printf("\n========== SYSTEM MEMORY INFORMATION ==========\n");

    if (GlobalMemoryStatusEx(&ms)) {
        printf("Memory Load       : %lu%%\n", ms.dwMemoryLoad);
        printf("Total RAM         : %.2f MiB\n",
               (double)ms.ullTotalPhys / MIB);
        printf("Available RAM     : %.2f MiB\n",
               (double)ms.ullAvailPhys / MIB);
        printf("Used RAM          : %.2f MiB\n",
               (double)(ms.ullTotalPhys - ms.ullAvailPhys) / MIB);
    } else {
        printf("Memory query failed: %lu\n",
               (unsigned long)GetLastError());
    }

    pi.cb = sizeof(pi);

    if (GetPerformanceInfo(&pi, sizeof(pi))) {
        printf("\nPage Size         : %lu bytes\n", pi.PageSize);
        printf("Total Commit      : %.2f MiB\n",
               (double)pi.CommitTotal * pi.PageSize / MIB);
        printf("Commit Limit      : %.2f MiB\n",
               (double)pi.CommitLimit * pi.PageSize / MIB);
    } else {
        printf("Commit query failed: %lu\n",
               (unsigned long)GetLastError());
    }

    snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);

    if (snap == INVALID_HANDLE_VALUE) {
        printf("Snapshot failed: %lu\n",
               (unsigned long)GetLastError());
        return;
    }

    puts("\nPID      Process                      WS MiB  Private MiB");
    puts("-----------------------------------------------------------");

    pe.dwSize = sizeof(pe);

    if (!Process32First(snap, &pe)) {
        printf("Enumeration start failed: %lu\n",
               (unsigned long)GetLastError());
        CloseHandle(snap);
        return;
    }

    do {
        HANDLE process;
        PROCESS_MEMORY_COUNTERS_EX pm = {0};
        DWORD error;

        ++total;

        printf("%-8lu %-28.28s ",
               (unsigned long)pe.th32ProcessID,
               pe.szExeFile);

        process = OpenProcess(
            PROCESS_QUERY_INFORMATION | PROCESS_VM_READ,
            FALSE,
            pe.th32ProcessID
        );

        if (process == NULL) {
            printf("N/A (open error %lu)\n",
                   (unsigned long)GetLastError());
            continue;
        }

        pm.cb = sizeof(pm);

        if (GetProcessMemoryInfo(
            process,
            (PROCESS_MEMORY_COUNTERS *)&pm,
            sizeof(pm))) {

            printf("%9.2f %12.2f\n",
                   (double)pm.WorkingSetSize / MIB,
                   (double)pm.PrivateUsage / MIB);

            ++measured;

        } else {
            error = GetLastError();
            printf("N/A (query error %lu)\n",
                   (unsigned long)error);
        }

        CloseHandle(process);

    } while (Process32Next(snap, &pe));

    end_error = GetLastError();
    CloseHandle(snap);

    if (end_error != ERROR_NO_MORE_FILES) {
        printf("Enumeration interrupted: %lu\n",
               (unsigned long)end_error);
    }

    printf("\nSnapshot entries: %lu; measured: %lu; unavailable: %lu\n",
           total, measured, total - measured);

    puts("Entries are existing processes, not simultaneous CPU runners.");
    puts("WS = resident working set; Private = private committed bytes.");
    puts("Values are sampled sequentially; N/A does not mean zero.");
}

int main(void)
{
    char command[32];

    do {
        report();

        puts("\nEnter refreshes; q then Enter exits.");

        if (fgets(command, sizeof(command), stdin) == NULL)
            break;

    } while (command[0] != 'q' && command[0] != 'Q');

    return 0;
}