#include "scheduler_internal.h"

const SchedulerOps rdrf_scheduler={
    .dpdrf=false,
    .extended_dpdrf=false,
    .start_full=drf_start_full,
    .arrival=rdrf_arrival,
    .departure=NULL,
    .dispatch_idle=drf_dispatch_idle,
    .full_complete=NULL,
    .reset_complete=drf_reset_complete,
    .step_complete=drf_step_complete
};
