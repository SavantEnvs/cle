/* launcher.c — a tiny ELF that exec()s a Python harness, forwarding argv.
 *
 * Mayhem requires every fuzz target `cmd:` to be an ELF binary, and cle is pure Python, so each Atheris
 * (libFuzzer) harness is a .py. This shim is what Mayhem launches: it points PYTHONPATH at the source
 * tree (so cle is imported from /mayhem, with no install step to redo after a patch) and execs
 * `python3 <PY_SCRIPT> <args...>`. Built with $DEBUG_FLAGS (DWARF <= 3), dynamically linked so the
 * verify-repo sabotage check (LD_PRELOAD) can neuter it.
 */
#include <stdlib.h>
#include <unistd.h>

#ifndef PY_SCRIPT
#error "define PY_SCRIPT"
#endif

int main(int argc, char **argv) {
    char **nv = (char **)malloc((size_t)(argc + 2) * sizeof(char *));
    if (!nv) return 1;
    setenv("PYTHONPATH", "/mayhem", 1);
    nv[0] = (char *)"python3";
    nv[1] = (char *)PY_SCRIPT;
    for (int i = 1; i < argc; i++) nv[i + 1] = argv[i];
    nv[argc + 1] = NULL;
    execvp("python3", nv);
    return 127;
}
