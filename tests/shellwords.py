"""The words of the first command in a shell line."""
import shlex


def words(cmd):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars="|;&")
    lex.whitespace_split = True
    lex.commenters = ""
    out = []
    for word in lex:
        if set(word) <= set("|;&"):
            break
        out.append(word)
    return out
