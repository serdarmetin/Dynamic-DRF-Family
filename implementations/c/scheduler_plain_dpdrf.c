#include "scheduler_internal.h"

/* Plain DPDRF reuses the same controller and admission policy but omits the
 * extension's one-pass extra-task buffer allocation. */
const SchedulerOps plain_dpdrf_scheduler={
    .dpdrf=true,
    .extended_dpdrf=false,
    .start_full=dpdrf_start_full,
    .arrival=dpdrf_arrival,
    .departure=dpdrf_departure,
    .dispatch_idle=NULL,
    .full_complete=dpdrf_full_complete,
    .reset_complete=NULL,
    .step_complete=NULL
};
