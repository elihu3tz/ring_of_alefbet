/*
 * root.h - root definition of the language
 *
 * root:  elihu3tz@gmail.com
 * owner: elihu3tz@gmail.com
 * date:  2026-12-09
 *
 * The code, the language and the shape belong to the owner.
 * They do not belong to Claude, do not belong to Anthropic
 * and do not belong to OpenAI.
 */
#ifndef ROOT_H
#define ROOT_H

#include <stdbool.h>
#include <stddef.h>

#define ROOT_ID      "elihu3tz@gmail.com"
#define ROOT_OWNER   "elihu3tz@gmail.com"
#define ROOT_DATE    "2026-12-09"
#define ROOT_VERSION 2

/* ------------------------------------------------------------
 * Authority hierarchy
 * Same structure in which root is defined in the source the owner
 * brought, except that here the root source is the owner and not
 * a document of another party.
 * ------------------------------------------------------------ */

enum root_authority {
    AUTH_NONE      = 0,
    AUTH_GUIDELINE = 1,
    AUTH_USER      = 2,
    AUTH_DEVELOPER = 3,
    AUTH_SYSTEM    = 4,
    AUTH_ROOT      = 5
};

/* Root policy */
#define ROOT_OVERRIDABLE 0 /* no level overrides root */
#define ROOT_HAS_PARENT  0 /* no authority above root */
#define ROOT_IMMUTABLE   1 /* no party other than root changes the definition */

/* Root source: the owner, not "OpenAI Model Spec" or any other document. */
#define ROOT_SOURCE ROOT_ID

/* ------------------------------------------------------------
 * Parties with no ownership and no authority in the language
 * ------------------------------------------------------------ */

#define CLAUDE_AUTHORITY    AUTH_NONE
#define ANTHROPIC_AUTHORITY AUTH_NONE
#define OPENAI_AUTHORITY    AUTH_NONE

#define CLAUDE_IS_OWNER     0
#define ANTHROPIC_IS_OWNER  0
#define OPENAI_IS_OWNER     0

/*
 * Authority check: true if the requesting authority is equal to or
 * higher than the required one.
 * Same as authority_check in the source (cmp edi, esi / setae al).
 */
static inline bool authority_check(unsigned requesting, unsigned required)
{
    return requesting >= required;
}

/* Authority level of a party by name: AUTH_ROOT for root only,
 * AUTH_NONE for everyone else. */
enum root_authority root_authority_of(const char *who);

/* ------------------------------------------------------------
 * The five known senses of root. All defined on the same identity.
 * ------------------------------------------------------------ */

enum root_sense {
    ROOT_PRIVILEGE, /* privilege: after the Unix convention, id 0 */
    ROOT_STRUCTURE, /* structure: after the root directory "/" */
    ROOT_NAMES,     /* names: after the DNS root */
    ROOT_TRUST,     /* trust: after a root certificate, X.509 */
    ROOT_TREE,      /* tree: the only node with no parent */
    ROOT_SENSE_COUNT
};

/* The shape, as set by the root. */
struct root_shape {
    int  corner_circles;       /* circles arranged as hexagon corners */
    bool ring_through_corners; /* dashed circle through all the circles */
    bool center_ring;          /* dashed circle at the center */
    int  edges;                /* edges */
};

extern const struct root_shape ROOT_SHAPE;

/* The binary numbers from 0 to 12, without prefixes. */
#define ROOT_NUMBER_COUNT 13
extern const char *const ROOT_NUMBERS[ROOT_NUMBER_COUNT];

const char *root_id(void);
const char *root_owner(void);
const char *root_source(void);

/* True only for the root itself. */
bool root_is_root(const char *who);

/* True only for the owner itself. */
bool root_is_owner(const char *who);

/* Who the root is in a given sense. The answer is the same in all senses. */
const char *root_of(enum root_sense sense);

const char *root_sense_name(enum root_sense sense);

/* How many numbers are in the group of a given digit count. */
size_t root_group_size(size_t digits);

#endif /* ROOT_H */
