#!/bin/tcsh -f
# SCH-K3 / IDENT / STATUS bit15
# bit15 = U8 overflow; bits14..0 = original status value.
# This is a custom status register, not tcsh's process exit status.

if ( $#argv > 1 ) goto usage
set raw = 404
if ( $#argv == 1 ) then
    set raw = "$argv[1]"
endif

echo "$raw" | grep -Eq '^(0|[1-9][0-9]{0,4})$'
if ( $status != 0 ) goto usage
if ( $raw > 32767 ) goto usage

@ u8 = $raw % 256
@ overflow = 0
if ( $raw > 255 ) @ overflow = 1

@ word = $raw + ( $overflow * 32768 )
@ bit15 = $word / 32768
@ recovered = $word % 32768
@ not8 = 255 - $u8
@ inv8 = ( $not8 + 1 ) % 256

# x XOR NOT(x) = FF; x AND NOT(x) = 00.
@ xor8 = 255
@ and8 = 0
@ nand8 = 255 - $and8

set binary = ""
foreach weight (32768 16384 8192 4096 2048 1024 512 256 128 64 32 16 8 4 2 1)
    @ b = ( $word / $weight ) % 2
    set binary = "${binary}${b}"
end

printf 'CHNK|STATUS|BIT15|%04X\n' $word
printf 'RAW=%d HEX=%04X\n' $raw $raw
printf 'STATUS=%d HEX=%04X BIN=%s\n' $word $word "$binary"
printf 'BIT15=%d OVERFLOW=%d\n' $bit15 $overflow
printf 'U8=%d HEX=%02X\n' $u8 $u8
printf 'NOT=%d HEX=%02X\n' $not8 $not8
printf 'INV=%d HEX=%02X\n' $inv8 $inv8
printf 'XOR=%02X AND=%02X NAND=%02X\n' $xor8 $and8 $nand8
printf 'RECOVERED_RAW=%d\n' $recovered

exit 0

usage:
echo "Usage: tcsh status-bit15.tcsh [decimal-status-0..32767]"
exit 2
