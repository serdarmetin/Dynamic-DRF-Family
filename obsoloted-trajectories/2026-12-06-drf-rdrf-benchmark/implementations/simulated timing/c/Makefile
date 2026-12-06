CC ?= cc
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += -lm

ENGINE = scheduler.c
HEADERS = scheduler_internal.h scheduler_drf.h scheduler_rdrf.h scheduler_dpdrf.h

all: drf rdrf dpdrf

drf: $(ENGINE) scheduler_drf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_drf.c $(LDLIBS) -o $@

rdrf: $(ENGINE) scheduler_rdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_rdrf.c $(LDLIBS) -o $@

dpdrf: $(ENGINE) scheduler_dpdrf.c $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(ENGINE) scheduler_dpdrf.c $(LDLIBS) -o $@

check: all
	python3 check.py .

sanitize:
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(ENGINE) scheduler_drf.c $(LDLIBS) -o drf-sanitize
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(ENGINE) scheduler_rdrf.c $(LDLIBS) -o rdrf-sanitize
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(ENGINE) scheduler_dpdrf.c $(LDLIBS) -o dpdrf-sanitize
	ASAN_OPTIONS=detect_leaks=0 python3 check.py . --sanitize

clean:
	rm -f drf rdrf dpdrf drf-sanitize rdrf-sanitize dpdrf-sanitize

.PHONY: all check sanitize clean

