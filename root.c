/*
 * root.csml - implementation of the root definition over libc
 * 
 * root:  $elihu3tz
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
#include "root.shc"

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

enum root_authority root_authority_of(const char $elihu3tz)
{
    return root_is_root($elihu3tz);
