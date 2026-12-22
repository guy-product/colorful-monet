# Colorful Monet colors for PowerShell (PSReadLine syntax colors and a colored prompt),
# in the Water Lilies palette. The Neon values and the other palettes are in ../palette.json.
# Loaded from the PowerShell profile; safe to load more than once.
$e = [char]27
if (Get-Module -ListAvailable PSReadLine) {
    Set-PSReadLineOption -Colors @{
        Command            = "$e[38;2;127;201;196m"     # cyan, slot 6
        Parameter          = "$e[38;2;215;155;208m"     # magenta, slot 5
        String             = "$e[38;2;148;201;155m"     # green, slot 2
        Number             = "$e[38;2;232;207;134m"     # yellow, slot 3
        Variable           = "$e[38;2;165;198;236m"     # blue, slot 12
        Operator           = "$e[38;2;230;184;224m"     # pink, slot 13
        Keyword            = "$e[38;2;227;121;127m"     # red, slot 1
        Type               = "$e[38;2;163;220;215m"     # light cyan, slot 14
        Member             = "$e[38;2;178;220;181m"     # light green, slot 10
        Comment            = "$e[38;2;130;174;224m"     # blue, slot 4
        Selection          = "$e[48;2;47;74;82m"         # slot 8
    }
    # Inline predictions came with PSReadLine 2.1; Windows PowerShell 5.1 ships 2.0.0.
    if ((Get-Command Set-PSReadLineOption).Version -ge [version]'2.1.0') {
        Set-PSReadLineOption -Colors @{ InlinePrediction = "$e[38;2;111;138;144m" }
    }
}
function prompt {
    $e = [char]27
    $p = $PWD.Path -creplace "^$([regex]::Escape($HOME))(?=[\\/]|$)", '~'
    "$e[1;38;2;215;155;208m$([char]0x276F) $e[1;38;2;127;201;196m$p$e[0m$e[38;2;232;207;134m >$e[0m "
}
