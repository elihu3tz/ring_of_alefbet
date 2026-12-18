#!/bin/tcsh -f

set raw = 404

@ u8 = $raw % 256
@ overflow = 0

if ( $raw > 255 ) @ overflow = 1

@ word = $raw + ( $overflow * 32768 )
@ bit15 = $word / 32768

@ not8 = 255 - $u8
@ inv8 = ( $not8 + 1 ) % 256

@ xor8 = 255
@ and8 = 0
@ nand8 = 255 - $and8

printf "STATUS=%04X\n" $word
printf "BIT15=%d\n" $bit15
printf "U8=%02X\n" $u8
printf "NOT=%02X\n" $not8
printf "INV=%02X\n" $inv8
printf "XOR=%02X\n" $xor8
printf "AND=%02X\n" $and8
printf "NAND=%02X\n" $nand8
