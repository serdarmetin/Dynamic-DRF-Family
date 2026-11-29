CC ?= cc
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += -lm

all: nrdrf rdrf dpdrf

nrdrf: scheduler_nrdrf.c scheduler_nrdrf.h
	$(CC) $(CPPFLAGS) $(CFLAGS) scheduler_nrdrf.c $(LDLIBS) -o $@

rdrf: scheduler_rdrf.c scheduler_rdrf.h
	$(CC) $(CPPFLAGS) $(CFLAGS) scheduler_rdrf.c $(LDLIBS) -o $@

dpdrf: scheduler_dpdrf.c scheduler_dpdrf.h
	$(CC) $(CPPFLAGS) $(CFLAGS) scheduler_dpdrf.c $(LDLIBS) -o $@

check: all
	python3 check.py .

sanitize:
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer scheduler_nrdrf.c $(LDLIBS) -o nrdrf-sanitize
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer scheduler_rdrf.c $(LDLIBS) -o rdrf-sanitize
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer scheduler_dpdrf.c $(LDLIBS) -o dpdrf-sanitize
	ASAN_OPTIONS=detect_leaks=0 python3 check.py . --sanitize

clean:
	rm -f nrdrf rdrf dpdrf nrdrf-sanitize rdrf-sanitize dpdrf-sanitize

.PHONY: all check sanitize clean
