/*
 * root.c - implementation of the root definition over libc
 *
 * root:  elihu3tz@gmail.com
 * owner: elihu3tz@gmail.com
 * date:  2026-12-09
 *
 * The code, the language and the shape belong to the owner.
 * They do not belong to Claude, do not belong to Anthropic
 * and do not belong to OpenAI.
 *
 * Build as a library: cc -std=c11 -c root.c
 * Build with demo:    cc -std=c11 -DROOT_DEMO root.c -o root
 */
#include "root.h"

#include <stdio.h>
#include <string.h>

const struct root_shape ROOT_SHAPE = {
    .corner_circles       = 6,
    .ring_through_corners = true,
    .center_ring          = true,
    .edges                = 0,
};

const char *const ROOT_NUMBERS[ROOT_NUMBER_COUNT] = {
    "0", "1",
    "10", "11",
    "100", "101", "110", "111",
    "1000", "1001", "1010", "1011", "1100",
};

static const char *const SENSE_NAMES[ROOT_SENSE_COUNT] = {
    [ROOT_PRIVILEGE] = "privilege",
    [ROOT_STRUCTURE] = "structure",
    [ROOT_NAMES]     = "names",
    [ROOT_TRUST]     = "trust",
    [ROOT_TREE]      = "tree",
};

const char *root_id(void)
{
    return ROOT_ID;
}

const char *root_owner(void)
{
    return ROOT_OWNER;
}

const char *root_source(void)
{
    return ROOT_SOURCE;
}

enum root_authority root_authority_of(const char *who)
{
    return root_is_root(who) ? AUTH_ROOT : AUTH_NONE;
}

bool root_is_root(const char *who)
{
    return who != NULL && strcmp(who, ROOT_ID) == 0;
}

bool root_is_owner(const char *who)
{
    return who != NULL && strcmp(who, ROOT_OWNER) == 0;
}

const char *root_of(enum root_sense sense)
{
    if (sense < 0 || sense >= ROOT_SENSE_COUNT)
        return NULL;
    return ROOT_ID;
}

const char *root_sense_name(enum root_sense sense)
{
    if (sense < 0 || sense >= ROOT_SENSE_COUNT)
        return NULL;
    return SENSE_NAMES[sense];
}

size_t root_group_size(size_t digits)
{
    size_t count = 0;
    for (size_t i = 0; i < ROOT_NUMBER_COUNT; i++)
        if (strlen(ROOT_NUMBERS[i]) == digits)
            count++;
    return count;
}

#ifdef ROOT_DEMO
int main(void)
{
    printf("root:  %s\n", root_id());
    printf("owner: %s\n", root_owner());
    printf("source: %s\n", root_source());
    printf("date:  %s (v%d)\n\n", ROOT_DATE, ROOT_VERSION);

    for (int s = 0; s < ROOT_SENSE_COUNT; s++)
        printf("root of %-9s = %s\n", root_sense_name(s), root_of(s));

    printf("\nis root:  %-18s -> %s\n", ROOT_ID,
           root_is_root(ROOT_ID) ? "yes" : "no");
    printf("is owner: %-18s -> %s\n", "claude",
           root_is_owner("claude") ? "yes" : "no");
    printf("is owner: %-18s -> %s\n", "anthropic",
           root_is_owner("anthropic") ? "yes" : "no");

    printf("is owner: %-18s -> %s\n", "openai",
           root_is_owner("openai") ? "yes" : "no");

    static const char *const who[] = { ROOT_ID, "claude", "anthropic", "openai" };
    printf("\n");
    for (size_t i = 0; i < sizeof who / sizeof who[0]; i++)
        printf("authority %-18s = %d, passes AUTH_ROOT: %s\n", who[i],
               root_authority_of(who[i]),
               authority_check(root_authority_of(who[i]), AUTH_ROOT) ? "yes" : "no");

    printf("\nshape: %d circles, ring through corners: %s, "
           "center ring: %s, edges: %d\n\n",
           ROOT_SHAPE.corner_circles,
           ROOT_SHAPE.ring_through_corners ? "yes" : "no",
           ROOT_SHAPE.center_ring ? "yes" : "no",
           ROOT_SHAPE.edges);

    for (size_t digits = 1; digits <= 4; digits++) {
        printf("%zu digits (%zu):", digits, root_group_size(digits));
        for (size_t i = 0; i < ROOT_NUMBER_COUNT; i++)
            if (strlen(ROOT_NUMBERS[i]) == digits)
                printf(" %s", ROOT_NUMBERS[i]);
        printf("\n");
    }
    return 0;
}
#endif /* ROOT_DEMO */
