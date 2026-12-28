// SPDX-License-Identifier: BSD-2-Clause-Patent
// Inactive board hooks for the Pad 8 text-console kernel. The shared UniXNU code names symbols that
// the Pad 6S Pro board normally defines; a static kernel link needs a definition for each.
// Every value means "not present". Replace each one when its real driver exists.
#include <stdbool.h>
#include <stdint.h>
#include <sys/types.h>

volatile uint32_t native_legacy_panel_off = 0;
volatile uint32_t native_external_display_active = 0;
volatile uint32_t sheng_system_sleeping = 0;
volatile int native_gpu_addon_stage = 0;

// Fail closed: no owner-verified root is ever accepted by this kernel.
volatile int native_owner_root_accepted = 0;
volatile dev_t native_owner_root_mount_device = (dev_t)-1;

bool sheng_sched_has_active_gpu_render(void);
bool
sheng_sched_has_active_gpu_render(void)
{
	return false;
}

void native_exit_trace(int pid, const char *name, int status);
void
native_exit_trace(int pid, const char *name, int status)
{
	(void)pid;
	(void)name;
	(void)status;
}
