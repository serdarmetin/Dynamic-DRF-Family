CC ?= cc
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += -lm

all: dpdrf

dpdrf: controller.c scheduler_dpdrf.c scheduler_internal.h scheduler_dpdrf.h
	$(CC) $(CPPFLAGS) $(CFLAGS) controller.c scheduler_dpdrf.c $(LDLIBS) -o $@

clean:
	rm -f dpdrf

.PHONY: all clean
