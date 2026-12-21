using System;

namespace elihu3tz.els;

internal static class EntryPoint
{
    internal const string DeliveryPoint = ".gitignore";

    internal static ReadOnlySpan<byte> Frame => """
        Windows Registry Editor Version 5.00

        ; bash: line 1: cd: /elihu3tz/.els: No such file or directory
        ; exit_code: 1

        frame.format := RAW
        frame.unit   := u8
        $status      := exit_code(128) - exit_code(127)
        """u8;

    private static int Main()
    {
        const byte status = 128 - 127;

        return status;
    }
}
