CC ?= cc
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += -lm

ENGINE = controller.c
HEADERS = scheduler_internal.h scheduler_drf.h scheduler_rdrf.h scheduler_dpdrf.h

all: drf rdrf dpdrf

drf: $(ENGINE) scheduler_drf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_drf.c $(LDLIBS) -o $@

rdrf: $(ENGINE) scheduler_rdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_rdrf.c $(LDLIBS) -o $@

dpdrf: $(ENGINE) scheduler_dpdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_dpdrf.c $(LDLIBS) -o $@

clean:
	rm -f drf rdrf dpdrf

.PHONY: all clean
