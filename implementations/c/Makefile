CC ?= cc
CPPFLAGS += $(shell pkg-config --cflags gmp)
CFLAGS ?= -O2 -g
CFLAGS += -std=c11 -Wall -Wextra -Wpedantic -Werror
LDLIBS += $(shell pkg-config --libs gmp) -lm

SOURCES = scheduler.c scheduler_nrdrf.c scheduler_rdrf.c \
          scheduler_dpdrf.c scheduler_plain_dpdrf.c
HEADERS = scheduler_internal.h scheduler_nrdrf.h scheduler_rdrf.h \
          scheduler_dpdrf.h scheduler_plain_dpdrf.h

dpdrf: $(SOURCES) $(HEADERS)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SOURCES) $(LDLIBS) -o $@

check: dpdrf
	python3 check.py ./dpdrf

sanitize:
	$(CC) $(CPPFLAGS) -std=c11 -g -O1 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined -fno-omit-frame-pointer $(SOURCES) $(LDLIBS) -o dpdrf-sanitize
	python3 check.py ./dpdrf-sanitize

clean:
	rm -f dpdrf dpdrf-sanitize

.PHONY: check sanitize clean
