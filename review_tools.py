"""Fixed reviewer operations; no model-supplied shell, Python, or eval."""
import ast
import json
import math
import operator
import shlex


# Executed by the task container's standard-library Python with isolated startup.
# Arguments are JSON data, never interpolated into this program. It never extracts
# archives or opens a file for writing. This is a tool boundary, not an OS sandbox.
INSPECT_SCRIPT = r'''
import io, json, os, stat, sys, zipfile

MAX_ARCHIVE = 32 * 1024 * 1024
MAX_MEMBER = 4 * 1024 * 1024
MAX_TEXT = 8192
MAX_ENTRIES = 100

def fail(reason):
    return {"status": "unsupported", "reason": reason, "verified": False}

def member_info(archive, name):
    matches = [info for info in archive.infolist() if info.filename == name]
    if len(matches) != 1:
        raise ValueError("archive member missing or ambiguous")
    info = matches[0]
    if info.is_dir() or info.flag_bits & 1:
        raise ValueError("directory or encrypted member unsupported")
    return info

def bounded_member(archive, name, limit):
    info = member_info(archive, name)
    with archive.open(info, "r") as stream:
        data = stream.read(limit + 1)
    return data, info.file_size

def inspect(args):
    path, action, member = args["path"], args["action"], args.get("member")
    details = os.lstat(path)
    if stat.S_ISLNK(details.st_mode):
        return fail("symlink inspection unsupported")
    if stat.S_ISDIR(details.st_mode):
        if action != "metadata" or member is not None:
            return fail("directory supports metadata only")
        entries = []
        with os.scandir(path) as listing:
            for entry in listing:
                if len(entries) == MAX_ENTRIES:
                    return {"status": "ok", "kind": "directory", "entries": entries, "truncated": True}
                entries.append({"name": entry.name, "symlink": entry.is_symlink(),
                                "directory": entry.is_dir(follow_symlinks=False)})
        return {"status": "ok", "kind": "directory", "entries": entries, "truncated": False}
    if not stat.S_ISREG(details.st_mode):
        return fail("only regular files and directories are supported")
    # O_NOFOLLOW plus fstat closes the leaf-symlink/special-file race after lstat.
    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(descriptor, "rb") as stream:
        details = os.fstat(stream.fileno())
        if not stat.S_ISREG(details.st_mode):
            return fail("only regular files are supported")
        size = details.st_size
        if action == "metadata" and member is None:
            return {"status": "ok", "kind": "file", "bytes": size,
                    "format_validation": "not performed"}
        if member is not None or action == "zip":
            if size > MAX_ARCHIVE:
                return fail("archive exceeds 32 MiB inspection limit")
            with zipfile.ZipFile(stream, "r") as archive:
                if member is not None:
                    info = member_info(archive, member)
                    if action == "metadata":
                        return {"status": "ok", "kind": "zip_member", "bytes": info.file_size,
                                "compressed_bytes": info.compress_size, "format_validation": "not performed"}
                    if action == "zip":
                        if info.file_size > MAX_MEMBER:
                            return fail("nested archive exceeds 4 MiB inspection limit")
                        data, unused = bounded_member(archive, member, MAX_MEMBER)
                        if len(data) > MAX_MEMBER:
                            return fail("nested archive exceeds 4 MiB inspection limit")
                        with zipfile.ZipFile(io.BytesIO(data), "r") as nested:
                            return catalog(nested)
                    data, size = bounded_member(archive, member, MAX_TEXT)
                else:
                    return catalog(archive)
        else:
            data = stream.read(MAX_TEXT + 1)
        truncated = len(data) > MAX_TEXT
        data = data[:MAX_TEXT]
        if b"\0" in data:
            return fail("binary content requires an unavailable format parser")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return fail("content is not complete UTF-8 text; format parser unavailable")
        return {"status": "ok", "kind": "text", "bytes": size, "text": text,
                "truncated": truncated, "format_validation": "raw text only; schema/engineering validity unverified"}

def catalog(archive):
    infos = archive.infolist()
    return {"status": "ok", "kind": "zip", "member_count": len(infos),
            "empty_file_count": sum(i.file_size == 0 and not i.is_dir() for i in infos),
            "members": [{"name": i.filename, "bytes": i.file_size, "compressed_bytes": i.compress_size,
                         "directory": i.is_dir(), "encrypted": bool(i.flag_bits & 1)} for i in infos[:MAX_ENTRIES]],
            "truncated": len(infos) > MAX_ENTRIES,
            "format_validation": "ZIP directory only; member contents/CRC/schema unverified"}

try:
    result = inspect(json.loads(sys.argv[1]))
except FileNotFoundError:
    result = {"status": "error", "reason": "path not found", "verified": False}
except (OSError, ValueError, KeyError, TypeError, RuntimeError, NotImplementedError, zipfile.BadZipFile):
    result = fail("inspection failed or format/member unsupported")
print(json.dumps(result, ensure_ascii=True))
'''


def inspection_command(args):
    if (not isinstance(args, dict) or set(args) - {"path", "action", "member"}
            or args.get("action", "metadata") not in {"metadata", "text", "zip"}):
        raise ValueError("unsupported inspection arguments")
    for key in ("path", "member"):
        if key in args and (not isinstance(args[key], str) or not args[key]
                            or len(args[key]) > 4096 or "\0" in args[key]):
            raise ValueError("invalid path or member name")
    if "path" not in args:
        raise ValueError("path required")
    payload = {"action": "metadata", **args}
    return "python3 -I -S -B -c " + shlex.quote(INSPECT_SCRIPT) + " " + shlex.quote(json.dumps(payload))


def calculate(expression):
    """Interpret bounded scalar arithmetic; no names, calls, indexing, or eval."""
    if not isinstance(expression, str) or not expression or len(expression) > 256:
        raise ValueError("use at most 256 characters of scalar arithmetic")
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError, RecursionError):
        raise ValueError("unsupported arithmetic expression") from None
    if sum(1 for _ in ast.walk(tree)) > 64:
        raise ValueError("arithmetic expression is too complex")
    operations = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                  ast.Div: operator.truediv, ast.Pow: operator.pow}

    def visit(node, depth=0):
        if depth > 16:
            raise ValueError("arithmetic expression is too deep")
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = float(node.value)
        elif isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            value = visit(node.operand, depth + 1) * (-1 if isinstance(node.op, ast.USub) else 1)
        elif isinstance(node, ast.BinOp) and type(node.op) in operations:
            left, right = visit(node.left, depth + 1), visit(node.right, depth + 1)
            if isinstance(node.op, ast.Pow) and (abs(right) > 12 or (left < 0 and not right.is_integer())):
                raise ValueError("power outside supported bounds")
            value = operations[type(node.op)](left, right)
        else:
            raise ValueError("only numeric literals and + - * / ** are supported")
        if not math.isfinite(value) or abs(value) > 1e100:
            raise ValueError("arithmetic result outside finite magnitude limit")
        return value

    try:
        return visit(tree.body)
    except (OverflowError, ZeroDivisionError, TypeError):
        raise ValueError("undefined or out-of-range arithmetic") from None
