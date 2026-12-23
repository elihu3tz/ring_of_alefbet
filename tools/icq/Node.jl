module Node

#=
* Copyright Brian White. All rights reserved.
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to
 * deal in the Software without restriction, including without limitation the
 * rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
 * sell copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in
 * all copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
 * FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
 * IN THE SOFTWARE.
 * Source: https://github.com/mscdex/node-oscar/blob/master/oscar.js
=#

export config

const config = """
let FLAP_CHANNELS =
    { CONN_NEW = 1
    , SNAC = 2
    , ERROR = 3
    , CONN_CLOSE = 4
    , KEEPALIVE = 5
    }

let SNAC_SERVICES =
    { GENERIC = 1
    , LOCATION = 2
    , LIST_MGMT = 3
    , ICBM = 4
    , INVITATION = 6
    , ADMIN = 7
    , POPUP = 8
    , PRIVACY_MGMT = 9
    , USER_LOOKUP = 10
    , USAGE_STATS = 11
    , CHAT_NAV = 13
    , CHAT = 14
    , DIR_SEARCH = 15
    , BART = 16
    , SSI = 19
    , ICQ_EXT = 21
    , AUTH = 23
    }

let SNAC_SERVICE_VERSIONS =
    [ { mapKey = SNAC_SERVICES.GENERIC, mapValue = 4 }
    , { mapKey = SNAC_SERVICES.LOCATION, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.LIST_MGMT, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.ICBM, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.INVITATION, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.ADMIN, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.POPUP, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.PRIVACY_MGMT, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.USER_LOOKUP, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.DIR_SEARCH, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.USAGE_STATS, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.CHAT_NAV, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.CHAT, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.BART, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.SSI, mapValue = 4 }
    , { mapKey = SNAC_SERVICES.ICQ_EXT, mapValue = 1 }
    ]

let SNAC_SERVICE_TOOL_IDS =
    [ { mapKey = SNAC_SERVICES.GENERIC, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.LOCATION, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.LIST_MGMT, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.ICBM, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.INVITATION, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.ADMIN, mapValue = 16 }
    , { mapKey = SNAC_SERVICES.POPUP, mapValue = 260 }
    , { mapKey = SNAC_SERVICES.PRIVACY_MGMT, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.USER_LOOKUP, mapValue = 272 }
    , { mapKey = SNAC_SERVICES.DIR_SEARCH, mapValue = 16 }
    , { mapKey = SNAC_SERVICES.USAGE_STATS, mapValue = 260 }
    , { mapKey = SNAC_SERVICES.CHAT_NAV, mapValue = 16 }
    , { mapKey = SNAC_SERVICES.CHAT, mapValue = 16 }
    , { mapKey = SNAC_SERVICES.BART, mapValue = 16 }
    , { mapKey = SNAC_SERVICES.SSI, mapValue = 16 }
    , { mapKey = SNAC_SERVICES.ICQ_EXT, mapValue = 272 }
    ]

let SNAC_SERVICE_TOOL_VERSIONS =
    [ { mapKey = SNAC_SERVICES.GENERIC, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.LOCATION, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.LIST_MGMT, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.ICBM, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.INVITATION, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.ADMIN, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.POPUP, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.PRIVACY_MGMT, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.USER_LOOKUP, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.DIR_SEARCH, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.USAGE_STATS, mapValue = 1 }
    , { mapKey = SNAC_SERVICES.CHAT_NAV, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.CHAT, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.BART, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.SSI, mapValue = 1577 }
    , { mapKey = SNAC_SERVICES.ICQ_EXT, mapValue = 1148 }
    ]

let TLV_TYPES =
    { SCREEN_NAME = 1
    , PASSWORD_NEW = 2
    , CLIENT_ID_STR = 3
    , ERROR_DESC_URL = 4
    , BOS_SERVER = 5
    , AUTH_COOKIE = 6
    , SNAC_VER = 7
    , ERROR = 8
    , DISCONNECT_REASON = 9
    , REDIRECT_HOST = 10
    , URL = 11
    , DEBUG = 12
    , SERVICE_ID = 13
    , CLIENT_COUNTRY = 14
    , CLIENT_LANG = 15
    , SCRIPT = 16
    , USER_EMAIL = 17
    , PASSWORD_OLD = 18
    , REG_STATUS = 19
    , DISTRIB_NUM = 20
    , PERSONAL_TEXT = 21
    , CLIENT_ID = 22
    , CLIENT_VER_MAJOR = 23
    , CLIENT_VER_MINOR = 24
    , CLIENT_VER_LESSER = 25
    , CLIENT_VER_BUILD = 26
    , PASSWORD_HASH = 37
    , LATEST_BETA_BUILD = 64
    , LATEST_BETA_INSTALL_URL = 65
    , LATEST_BETA_INFO_URL = 66
    , LATEST_BETA_VER = 67
    , LATEST_REL_BUILD = 68
    , LATEST_REL_INSTALL_URL = 69
    , LATEST_REL_INFO_URL = 70
    , LATEST_REL_VER = 71
    , LATEST_BETA_DIGEST = 72
    , LATEST_REL_DIGEST = 73
    , MULTI_CONN = 74
    , CHANGE_PASS_URL = 84
    }

let DISCONNECT_REASONS =
    { DONE = 0
    , LOCAL_CLOSED = 1
    , REMOTE_CLOSED = 2
    , REMOTE_REFUSED = 3
    , LOST_CONN = 4
    , INVALID_DATA = 5
    , UNABLE_TO_CONNECT = 6
    , RETRYING = 7
    }

let GLOBAL_ERRORS =
    { BAD_SNAC_HEADER = 1
    , SERVER_RATE_LIMIT = 2
    , CLIENT_RATE_LIMIT = 3
    , RECIPIENT_UNAVAIL = 4
    , SERVICE_UNAVAIL = 5
    , SERVICE_UNDEFINED = 6
    , SNAC_OBSOLETE = 7
    , SERVER_UNSUPPORTED = 8
    , CLIENT_UNSUPPORTED = 9
    , CLIENT_REFUSED = 10
    , REPLY_OVERSIZED = 11
    , RESPONSES_LOST = 12
    , REQUEST_DENIED = 13
    , BAD_SNAC_FORMAT = 14
    , NOT_PRIVILEGED = 15
    , RECIPIENT_BLOCKED = 16
    , EVIL_SENDER = 17
    , EVIL_RECEIVER = 18
    , USER_TEMP_UNAVAIL = 19
    , NO_MATCH = 20
    , LIST_OVERFLOW = 21
    , REQUEST_VAGUE = 22
    , SERVER_QUEUE_FULL = 23
    , NOT_ON_AOL = 24
    }

let GLOBAL_ERRORS_TEXT =
    [ { mapKey = GLOBAL_ERRORS.BAD_SNAC_HEADER, mapValue = "Invalid SNAC header" }
    , { mapKey = GLOBAL_ERRORS.SERVER_RATE_LIMIT, mapValue = "Server rate limit exceeded" }
    , { mapKey = GLOBAL_ERRORS.CLIENT_RATE_LIMIT, mapValue = "Client rate limit exceeded" }
    , { mapKey = GLOBAL_ERRORS.RECIPIENT_UNAVAIL, mapValue = "Recipient is not logged in" }
    , { mapKey = GLOBAL_ERRORS.SERVICE_UNAVAIL, mapValue = "Requested service unavailable" }
    , { mapKey = GLOBAL_ERRORS.SERVICE_UNDEFINED, mapValue = "Requested service not defined" }
    , { mapKey = GLOBAL_ERRORS.SNAC_OBSOLETE, mapValue = "You sent an obsolete SNAC" }
    , { mapKey = GLOBAL_ERRORS.SERVER_UNSUPPORTED, mapValue = "Not supported by server" }
    , { mapKey = GLOBAL_ERRORS.CLIENT_UNSUPPORTED, mapValue = "Not supported by client" }
    , { mapKey = GLOBAL_ERRORS.CLIENT_REFUSED, mapValue = "Refused by client" }
    , { mapKey = GLOBAL_ERRORS.REPLY_OVERSIZED, mapValue = "Reply too big" }
    , { mapKey = GLOBAL_ERRORS.RESPONSES_LOST, mapValue = "Responses lost" }
    , { mapKey = GLOBAL_ERRORS.REQUEST_DENIED, mapValue = "Request denied" }
    , { mapKey = GLOBAL_ERRORS.BAD_SNAC_FORMAT, mapValue = "Incorrect SNAC format" }
    , { mapKey = GLOBAL_ERRORS.NOT_PRIVILEGED, mapValue = "Insufficient rights" }
    , { mapKey = GLOBAL_ERRORS.RECIPIENT_BLOCKED, mapValue = "In local permit/deny (recipient blocked)" }
    , { mapKey = GLOBAL_ERRORS.EVIL_SENDER, mapValue = "Sender too evil" }
    , { mapKey = GLOBAL_ERRORS.EVIL_RECEIVER, mapValue = "Receiver too evil" }
    , { mapKey = GLOBAL_ERRORS.USER_TEMP_UNAVAIL, mapValue = "User temporarily unavailable" }
    , { mapKey = GLOBAL_ERRORS.NO_MATCH, mapValue = "No match" }
    , { mapKey = GLOBAL_ERRORS.LIST_OVERFLOW, mapValue = "List overflow" }
    , { mapKey = GLOBAL_ERRORS.REQUEST_VAGUE, mapValue = "Request ambiguous" }
    , { mapKey = GLOBAL_ERRORS.SERVER_QUEUE_FULL, mapValue = "Server queue full" }
    , { mapKey = GLOBAL_ERRORS.NOT_ON_AOL, mapValue = "Not while on AOL" }
    ]

let DEFAULT_RATE_GROUP = 1

let RATE_UPDATES =
    { INVALID = 0
    , CHANGED = 1
    , WARNING = 2
    , LIMIT = 3
    , LIMIT_CLEARED = 4
    }

let RATE_UPDATES_TEXT =
    [ { mapKey = RATE_UPDATES.INVALID, mapValue = "Invalid rate limit change" }
    , { mapKey = RATE_UPDATES.CHANGED, mapValue = "Rate limits have changed" }
    , { mapKey = RATE_UPDATES.WARNING, mapValue = "Rate limit warning in effect" }
    , { mapKey = RATE_UPDATES.LIMIT, mapValue = "Rate limit in effect" }
    , { mapKey = RATE_UPDATES.LIMIT_CLEARED, mapValue = "Rate limit no longer in effect" }
    ]

let AUTH_ERRORS =
    { LOGIN_INVALID1 = 1
    , SERVICE_DOWN1 = 2
    , OTHER = 3
    , LOGIN_INVALID2 = 4
    , LOGIN_INVALID3 = 5
    , BAD_INPUT = 6
    , ACCOUNT_INVALID = 7
    , ACCOUNT_DELETED = 8
    , ACCOUNT_EXPIRED = 9
    , NO_DB_ACCESS = 10
    , NO_RESOLVER_ACCESS = 11
    , DB_FIELDS_INVALID = 12
    , BAD_DB_STATUS = 13
    , BAD_RESOLVER_STATUS = 14
    , INTERNAL = 15
    , SERVICE_DOWN2 = 16
    , ACCOUNT_SUSPENDED = 17
    , DB_SEND = 18
    , DB_LINK = 19
    , RESERVATION_MAP = 20
    , RESERVATION_LINK = 21
    , MAX_IP_CONN = 22
    , MAX_IP_CONN_RESERVATION = 23
    , RATE_RESERVATION = 24
    , HEAVILY_WARNED = 25
    , TIMEOUT_RESERVATION = 26
    , CLIENT_UPGRADE_REQ = 27
    , CLINET_UPGRADE_REC = 28
    , RATE_LIMIT_EXCEED = 29
    , CANNOT_REGISTER = 30
    , INVALID_SECURID = 32
    , ACCOUNT_SUSPENDED_AGE = 34
    }

let AUTH_ERRORS_TEXT =
    [ { mapKey = AUTH_ERRORS.LOGIN_INVALID1, mapValue = "Invalid nick or password" }
    , { mapKey = AUTH_ERRORS.SERVICE_DOWN1, mapValue = "Service temporarily unavailable" }
    , { mapKey = AUTH_ERRORS.OTHER, mapValue = "All other errors" }
    , { mapKey = AUTH_ERRORS.LOGIN_INVALID2, mapValue = "Incorrect nick or password" }
    , { mapKey = AUTH_ERRORS.LOGIN_INVALID3, mapValue = "Mismatch nick or password" }
    , { mapKey = AUTH_ERRORS.BAD_INPUT, mapValue = "Internal client error (bad input to authorizer)" }
    , { mapKey = AUTH_ERRORS.ACCOUNT_INVALID, mapValue = "Invalid account" }
    , { mapKey = AUTH_ERRORS.ACCOUNT_DELETED, mapValue = "Deleted account" }
    , { mapKey = AUTH_ERRORS.ACCOUNT_EXPIRED, mapValue = "Expired account" }
    , { mapKey = AUTH_ERRORS.NO_DB_ACCESS, mapValue = "No access to database" }
    , { mapKey = AUTH_ERRORS.NO_RESOLVER_ACCESS, mapValue = "No access to resolver" }
    , { mapKey = AUTH_ERRORS.DB_FIELDS_INVALID, mapValue = "Invalid database fields" }
    , { mapKey = AUTH_ERRORS.BAD_DB_STATUS, mapValue = "Bad database status" }
    , { mapKey = AUTH_ERRORS.BAD_RESOLVER_STATUS, mapValue = "Bad resolver status" }
    , { mapKey = AUTH_ERRORS.INTERNAL, mapValue = "Internal error" }
    , { mapKey = AUTH_ERRORS.SERVICE_DOWN2, mapValue = "Service temporarily offline" }
    , { mapKey = AUTH_ERRORS.ACCOUNT_SUSPENDED, mapValue = "Suspended account" }
    , { mapKey = AUTH_ERRORS.DB_SEND, mapValue = "DB send error" }
    , { mapKey = AUTH_ERRORS.DB_LINK, mapValue = "DB link error" }
    , { mapKey = AUTH_ERRORS.RESERVATION_MAP, mapValue = "Reservation map error" }
    , { mapKey = AUTH_ERRORS.RESERVATION_LINK, mapValue = "Reservation link error" }
    , { mapKey = AUTH_ERRORS.MAX_IP_CONN, mapValue = "The number of users connected from this IP has reached the maximum" }
    , { mapKey = AUTH_ERRORS.MAX_IP_CONN_RESERVATION, mapValue = "The number of users connected from this IP has reached the maximum (reservation)" }
    , { mapKey = AUTH_ERRORS.RATE_RESERVATION, mapValue = "Rate limit exceeded (reservation). Please try to reconnect in a few minutes" }
    , { mapKey = AUTH_ERRORS.HEAVILY_WARNED, mapValue = "User too heavily warned" }
    , { mapKey = AUTH_ERRORS.TIMEOUT_RESERVATION, mapValue = "Reservation timeout" }
    , { mapKey = AUTH_ERRORS.CLIENT_UPGRADE_REQ, mapValue = "You are using an older version of ICQ. Upgrade required" }
    , { mapKey = AUTH_ERRORS.CLINET_UPGRADE_REC, mapValue = "You are using an older version of ICQ. Upgrade recommended" }
    , { mapKey = AUTH_ERRORS.RATE_LIMIT_EXCEED, mapValue = "Rate limit exceeded. Please try to reconnect in a few minutes" }
    , { mapKey = AUTH_ERRORS.CANNOT_REGISTER, mapValue = "Can't register on the ICQ network. Reconnect in a few minutes" }
    , { mapKey = AUTH_ERRORS.INVALID_SECURID, mapValue = "Invalid SecurID" }
    , { mapKey = AUTH_ERRORS.ACCOUNT_SUSPENDED_AGE, mapValue = "Account suspended because of your age (age < 13)" }
    ]

let MOTD_TYPES =
    { MAND_UPGRADE = 1
    , REC_UPGRADE = 2
    , SYS_ANNOUNCE = 3
    , NORMAL = 4
    , NEWS = 6
    }

let DC_TYPES =
    { DC_DISABLED = 0
    , DC_HTTPS = 1
    , DC_SOCKS = 2
    , DC_NORMAL = 4
    , DC_WEB = 6
    }

let DC_PROTOCOLS =
    { DCP_ICQ98 = 4
    , DCP_ICQ99 = 6
    , DCP_ICQ2000 = 7
    , DCP_ICQ2001 = 8
    , DCP_ICQLITE = 9
    , DCP_ICQ2003B = 10
    }

let USER_CLASSES =
    { UNCONFIRMED = 1
    , ADMIN = 2
    , STAFF = 4
    , COMMERCIAL = 8
    , FREE = 16
    , AWAY = 32
    , ICQ = 64
    , WIRELESS = 128
    , UNKNOWN100 = 256
    , UNKNOWN200 = 512
    , BOT = 1024
    , UNKNOWN800 = 2048
    }

let USER_STATUSES =
    { ONLINE = 0
    , AWAY = 1
    , DND = 2
    , NA = 4
    , OCCUPIED = 16
    , FREE4CHAT = 32
    , INVISIBLE = 256
    , EVIL = 12288
    , DEPRESSION = 16384
    , ATHOME = 20480
    , ATWORK = 24576
    , LUNCH = 8193
    , OFFLINE = 65535
    }

let USER_FLAGS =
    { WEBAWARE = 1
    , SHOWIP = 2
    , BIRTHDAY = 8
    , WEBFRONT = 32
    , DCDISABLED = 256
    , HOMEPAGE = 512
    , DCAUTH = 4096
    , DCCONT = 8192
    }

let MESSAGE_TYPES =
    { PLAIN = 1
    , CHAT = 2
    , FILEREQ = 3
    , URL = 4
    , AUTHREQ = 6
    , AUTHDENY = 7
    , AUTHOK = 8
    , SERVER = 9
    , ADDED = 12
    , WWP = 13
    , EEXPRESS = 14
    , CONTACTS = 19
    , PLUGIN = 26
    , AUTOAWAY = 232
    , AUTOBUSY = 233
    , AUTONA = 234
    , AUTODND = 235
    , AUTOFFC = 236
    }

let MESSAGE_FLAGS =
    { NORMAL = 1
    , AUTO = 3
    , MULTI = 128
    }

let ICBM_FLAGS =
    { CHANNEL_MSGS_ALLOWED = 1
    , MISSED_CALLS_ENABLED = 2
    , TYPING_NOTIFICATIONS = 4
    , EVENTS_ALLOWED = 8
    , SMS_SUPPORTED = 16
    , OFFLINE_MSGS_ALLOWED = 256
    , USE_HTML_FOR_ICQ = 1024
    }

let ICBM_RENDEZVOUS_STATUSES =
    { REQUEST = 0
    , CANCEL = 1
    , ACCEPT = 2
    }

let ICBM_MISSED_REASONS =
    { INVALID = 0
    , TOO_BIG = 1
    , RATE_EXCEEDED = 2
    , SENDER_EVIL = 3
    , SELF_EVIL = 4
    }

let ICBM_MSG_FLAGS =
    { AWAY = 1
    , ACK = 2
    , REQ_ICON = 16
    , HAS_ICON = 32
    , SUBENC_MACINTOSH = 64
    , CUSTOM_FEATURES = 128
    , OFFLINE = 2048
    }

let ICBM_MSG_CHARSETS =
    { ASCII = 0
    , UNICODE = 2
    , LATIN1 = 3
    }

let ICBM_ERRORS =
    { USER_OFFLINE = 4
    , USER_UNSUPPORTED_MSG = 9
    , MSG_INVALID = 14
    , BLOCKED = 16
    }

let ICBM_SUBCODE_ERRORS =
    { REMOTE_IM_OFF = 1
    , REMOTE_RESTRICTED_BY_PC = 2
    , SMS_NEED_LEGAL = 3
    , SMS_NO_DISCLAIMER = 4
    , SMS_COUNTRY_UNALLOWED = 5
    , SMS_UNKNOWN_COUNTRY = 8
    , CANNOT_INIT_IM = 9
    , IM_UNALLOWED = 10
    , USAGE_LIMIT = 11
    , DAILY_USAGE_LIMIT = 12
    , MONTHLY_USAGE_LIMIT = 13
    , OFFLINE_IM_UNACCEPTED = 14
    , OFFLINE_IM_EXCEED_MAX = 15
    }

let ICBM_ERRORS_TEXT =
    [ { mapKey = ICBM_ERRORS.USER_OFFLINE, mapValue = "You are trying to send a message to an offline user" }
    , { mapKey = ICBM_ERRORS.USER_UNSUPPORTED_MSG, mapValue = "This type of message is not supported by that user" }
    , { mapKey = ICBM_ERRORS.MSG_INVALID, mapValue = "Message is invalid (incorrect format)" }
    , { mapKey = ICBM_ERRORS.BLOCKED, mapValue = "Receiver/Sender is blocked" }
    ]

let ICBM_SUBCODE_ERRORS_TEXT =
    [ { mapKey = ICBM_SUBCODE_ERRORS.REMOTE_IM_OFF, mapValue = "User is not accepting incoming IMs" }
    , { mapKey = ICBM_SUBCODE_ERRORS.REMOTE_RESTRICTED_BY_PC, mapValue = "The user denied the IM because of parental controls" }
    , { mapKey = ICBM_SUBCODE_ERRORS.SMS_NEED_LEGAL, mapValue = "User tried to send a message to an SMS user and is required to accept the legal text first" }
    , { mapKey = ICBM_SUBCODE_ERRORS.SMS_NO_DISCLAIMER, mapValue = "Client tried to send a message to an SMS user without the character counter being displayed" }
    , { mapKey = ICBM_SUBCODE_ERRORS.SMS_COUNTRY_UNALLOWED, mapValue = "Client tried to send a message to an SMS user but the SMS matrix said the country code combination not permitted" }
    , { mapKey = ICBM_SUBCODE_ERRORS.SMS_UNKNOWN_COUNTRY, mapValue = "Client tried to send to an SMS user but the server could not determine the country" }
    , { mapKey = ICBM_SUBCODE_ERRORS.CANNOT_INIT_IM, mapValue = "An IM cannot be initiated by a bot" }
    , { mapKey = ICBM_SUBCODE_ERRORS.IM_UNALLOWED, mapValue = "An IM is not allowed by a consumer bot to a user" }
    , { mapKey = ICBM_SUBCODE_ERRORS.USAGE_LIMIT, mapValue = "An IM is not allowed by a consumer bot due to reaching a generic usage limit (not common)" }
    , { mapKey = ICBM_SUBCODE_ERRORS.DAILY_USAGE_LIMIT, mapValue = "An IM is not allowed by a consumer bot due to reaching the daily usage limit" }
    , { mapKey = ICBM_SUBCODE_ERRORS.MONTHLY_USAGE_LIMIT, mapValue = "An IM is not allowed by consumer bot due to reaching the monthly usage limit" }
    , { mapKey = ICBM_SUBCODE_ERRORS.OFFLINE_IM_UNACCEPTED, mapValue = "User does not accept offline IMs" }
    , { mapKey = ICBM_SUBCODE_ERRORS.OFFLINE_IM_EXCEED_MAX, mapValue = "User exceeded max offline IM storage limit" }
    ]

let CAPABILITIES =
    { INTEROPERATE = [ 9, 70, 19, 77, 76, 127, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , XHTML_IM = [ 9, 70, 0, 2, 76, 127, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , SEND_FILE = [ 9, 70, 19, 67, 76, 127, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , CHAT = [ 116, 143, 36, 32, 98, 135, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , ICQ_UTF8 = [ 9, 70, 19, 78, 76, 127, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , BUDDY_ICON = [ 9, 70, 19, 70, 76, 127, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , SEND_CONTACT_LIST = [ 9, 70, 19, 75, 76, 127, 17, 209, 130, 34, 68, 69, 83, 84, 0, 0 ]
    , TYPING = [ 86, 63, 200, 9, 11, 111, 65, 189, 159, 121, 66, 38, 9, 223, 162, 243 ]
    }

let SSI_ACK_RESULTS =
    { SUCCESS = 0
    , DB_ERROR = 1
    , NOT_FOUND = 2
    , EXISTS = 3
    , UNAVAILABLE = 4
    , BAD_REQUEST = 10
    , DB_TIMEOUT = 11
    , MAX_REACHED = 12
    , NOT_EXECUTED = 13
    , AUTH_REQUIRED = 14
    , BAD_LOGINID = 16
    , OVER_CONTACT_LIMIT = 17
    , INSERT_SMART_GROUP = 20
    , TIMEOUT = 26
    }

let SSI_ACK_RESULTS_TEXT =
    [ { mapKey = SSI_ACK_RESULTS.DB_ERROR, mapValue = "A database error occurred" }
    , { mapKey = SSI_ACK_RESULTS.NOT_FOUND, mapValue = "The item to be modified or deleted could not be found" }
    , { mapKey = SSI_ACK_RESULTS.EXISTS, mapValue = "The item to be added already exists" }
    , { mapKey = SSI_ACK_RESULTS.UNAVAILABLE, mapValue = "Server or database is not available" }
    , { mapKey = SSI_ACK_RESULTS.BAD_REQUEST, mapValue = "The request was malformed" }
    , { mapKey = SSI_ACK_RESULTS.DB_TIMEOUT, mapValue = "The database timed out" }
    , { mapKey = SSI_ACK_RESULTS.MAX_REACHED, mapValue = "The maximum number of this item type has been reached" }
    , { mapKey = SSI_ACK_RESULTS.NOT_EXECUTED, mapValue = "The action failed due to another error in the same request" }
    , { mapKey = SSI_ACK_RESULTS.AUTH_REQUIRED, mapValue = "This contact requires authorization before adding" }
    , { mapKey = SSI_ACK_RESULTS.BAD_LOGINID, mapValue = "Bad loginId" }
    , { mapKey = SSI_ACK_RESULTS.OVER_CONTACT_LIMIT, mapValue = "Too many contacts" }
    , { mapKey = SSI_ACK_RESULTS.INSERT_SMART_GROUP, mapValue = "Attempted to add a contact to a smart group" }
    , { mapKey = SSI_ACK_RESULTS.TIMEOUT, mapValue = "The request timed out" }
    ]

let SSI_ROOT_GROUP =
    { name = ""
    , group = 0
    , item = 0
    , type = 1
    }

let SSI_PREFS =
    { PERMIT_ALL = 1
    , DENY_ALL = 2
    , PERMIT_SOME = 3
    , DENY_SOME = 4
    , PERMIT_ON_LIST = 5
    }

let CHAT_PERMS =
    { NONE = 0
    , CREATE_ROOM = 1
    , CREATE_EXCHG = 2
    }

let CHAT_FLAGS =
    { EVILABLE = 1
    , NAV_ONLY = 2
    , CAN_INSTANCE = 3
    , CAN_PEEK = 4
    }

let TYPING_NOTIFY =
    { FINISH = 0
    , TEXT_ENTERED = 1
    , START = 2
    , CLOSED = 15
    }

let NO_FLAGS = 0

let MAX_SN_LEN = 97

let MAX_MSG_LEN = 2544

let MAX_ICON_LEN = 7168

let KEEPALIVE_INTERVAL = 60 * 1000

let SERVER_AOL = "login.oscar.aol.com"

let SERVER_ICQ = "login.icq.com"

let hexyFormat = { caps = "upper", format = "twos", numbering = "none", groupSpacing = 2 }

let options =
    { connection =
        { username = ""
        , password = ""
        , host = SERVER_AOL
        , port = 5190
        , connTimeout = 10000
        , allowMultiLogin = True
        , debug = False
        }
    , other =
        { initialStatus = USER_STATUSES.ONLINE
        , initialFlags = USER_FLAGS.DCDISABLED
        }
    }

let idle =
    { channel = FLAP_CHANNELS.SNAC
    , service = SNAC_SERVICES.GENERIC
    , subtype = 17
    , flags = NO_FLAGS
    , bytes = 4
    , byteOrder = "big-endian"
    , unit = "seconds"
    , active = 0
    }

in  { FLAP_CHANNELS = FLAP_CHANNELS
    , SNAC_SERVICES = SNAC_SERVICES
    , SNAC_SERVICE_VERSIONS = SNAC_SERVICE_VERSIONS
    , SNAC_SERVICE_TOOL_IDS = SNAC_SERVICE_TOOL_IDS
    , SNAC_SERVICE_TOOL_VERSIONS = SNAC_SERVICE_TOOL_VERSIONS
    , TLV_TYPES = TLV_TYPES
    , DISCONNECT_REASONS = DISCONNECT_REASONS
    , GLOBAL_ERRORS = GLOBAL_ERRORS
    , GLOBAL_ERRORS_TEXT = GLOBAL_ERRORS_TEXT
    , DEFAULT_RATE_GROUP = DEFAULT_RATE_GROUP
    , RATE_UPDATES = RATE_UPDATES
    , RATE_UPDATES_TEXT = RATE_UPDATES_TEXT
    , AUTH_ERRORS = AUTH_ERRORS
    , AUTH_ERRORS_TEXT = AUTH_ERRORS_TEXT
    , MOTD_TYPES = MOTD_TYPES
    , DC_TYPES = DC_TYPES
    , DC_PROTOCOLS = DC_PROTOCOLS
    , USER_CLASSES = USER_CLASSES
    , USER_STATUSES = USER_STATUSES
    , USER_FLAGS = USER_FLAGS
    , MESSAGE_TYPES = MESSAGE_TYPES
    , MESSAGE_FLAGS = MESSAGE_FLAGS
    , ICBM_FLAGS = ICBM_FLAGS
    , ICBM_RENDEZVOUS_STATUSES = ICBM_RENDEZVOUS_STATUSES
    , ICBM_MISSED_REASONS = ICBM_MISSED_REASONS
    , ICBM_MSG_FLAGS = ICBM_MSG_FLAGS
    , ICBM_MSG_CHARSETS = ICBM_MSG_CHARSETS
    , ICBM_ERRORS = ICBM_ERRORS
    , ICBM_SUBCODE_ERRORS = ICBM_SUBCODE_ERRORS
    , ICBM_ERRORS_TEXT = ICBM_ERRORS_TEXT
    , ICBM_SUBCODE_ERRORS_TEXT = ICBM_SUBCODE_ERRORS_TEXT
    , CAPABILITIES = CAPABILITIES
    , SSI_ACK_RESULTS = SSI_ACK_RESULTS
    , SSI_ACK_RESULTS_TEXT = SSI_ACK_RESULTS_TEXT
    , SSI_ROOT_GROUP = SSI_ROOT_GROUP
    , SSI_PREFS = SSI_PREFS
    , CHAT_PERMS = CHAT_PERMS
    , CHAT_FLAGS = CHAT_FLAGS
    , TYPING_NOTIFY = TYPING_NOTIFY
    , NO_FLAGS = NO_FLAGS
    , MAX_SN_LEN = MAX_SN_LEN
    , MAX_MSG_LEN = MAX_MSG_LEN
    , MAX_ICON_LEN = MAX_ICON_LEN
    , KEEPALIVE_INTERVAL = KEEPALIVE_INTERVAL
    , SERVER_AOL = SERVER_AOL
    , SERVER_ICQ = SERVER_ICQ
    , hexyFormat = hexyFormat
    , options = options
    , idle = idle
    }
"""

end # module Node
