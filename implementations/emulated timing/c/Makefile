CC ?= cc
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror -pthread
LDLIBS += -lm -pthread

ENGINE = controller.c
HEADERS = scheduler_internal.h scheduler_nrdrf.h scheduler_rdrf.h scheduler_dpdrf.h

all: nrdrf rdrf dpdrf

nrdrf: $(ENGINE) scheduler_nrdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_nrdrf.c $(LDLIBS) -o $@

rdrf: $(ENGINE) scheduler_rdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_rdrf.c $(LDLIBS) -o $@

dpdrf: $(ENGINE) scheduler_dpdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_dpdrf.c $(LDLIBS) -o $@

clean:
	rm -f nrdrf rdrf dpdrf

.PHONY: all clean
