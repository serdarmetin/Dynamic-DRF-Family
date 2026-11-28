CC ?= cc
CPPFLAGS += $(shell pkg-config --cflags gmp)
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell pkg-config --libs gmp) -lm

dpdrf: scheduler.c
	$(CC) $(CPPFLAGS) $(CFLAGS) $< $(LDLIBS) -o $@

check: dpdrf
	python3 check.py ./dpdrf

sanitize:
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer scheduler.c $(LDLIBS) -o dpdrf-sanitize
	python3 check.py ./dpdrf-sanitize

clean:
	rm -f dpdrf dpdrf-sanitize

.PHONY: check sanitize clean
