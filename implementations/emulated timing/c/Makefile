CC ?= cc
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += -lm

all: dpdrf balanced_drf target_drf reverse_drf

dpdrf: controller.c scheduler_dpdrf.c scheduler_internal.h scheduler_dpdrf.h
	$(CC) $(CPPFLAGS) $(CFLAGS) controller.c scheduler_dpdrf.c $(LDLIBS) -o $@

clean:
	rm -f dpdrf balanced_drf target_drf reverse_drf

.PHONY: all clean

balanced_drf: controller.c scheduler_balanced_drf.c scheduler_internal.h
	$(CC) $(CPPFLAGS) $(CFLAGS) controller.c scheduler_balanced_drf.c $(LDLIBS) -o $@

target_drf reverse_drf: %: controller.c scheduler_%.c scheduler_internal.h
	$(CC) $(CPPFLAGS) $(CFLAGS) controller.c scheduler_$*.c $(LDLIBS) -o $@
