CC ?= cc
CPPFLAGS += $(shell pkg-config --cflags gmp)
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell pkg-config --libs gmp) -lm

ENGINE = scheduler.c
HEADERS = scheduler_internal.h scheduler_nrdrf.h scheduler_rdrf.h scheduler_dpdrf.h

all: nrdrf rdrf dpdrf

nrdrf: $(ENGINE) scheduler_nrdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_nrdrf.c $(LDLIBS) -o $@

rdrf: $(ENGINE) scheduler_rdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_rdrf.c $(LDLIBS) -o $@

dpdrf: $(ENGINE) scheduler_dpdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_dpdrf.c $(LDLIBS) -o $@

check: all
	python3 check.py .

sanitize:
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(ENGINE) scheduler_nrdrf.c $(LDLIBS) -o nrdrf-sanitize
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(ENGINE) scheduler_rdrf.c $(LDLIBS) -o rdrf-sanitize
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(ENGINE) scheduler_dpdrf.c $(LDLIBS) -o dpdrf-sanitize
	python3 check.py . --sanitize

clean:
	rm -f nrdrf rdrf dpdrf nrdrf-sanitize rdrf-sanitize dpdrf-sanitize

.PHONY: all check sanitize clean
