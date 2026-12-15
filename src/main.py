"""Assembler for educational virtual machine (UVM), stages 1-2."""
import sys
import os
import argparse
import struct

COMMANDS = {
    "LOAD_CONST": {"opcode": 45, "fields": 3},
    "MEM_READ": {"opcode": 42, "fields": 3},
    "MEM_WRITE": {"opcode": 34, "fields": 3},
    "BSWAP": {"opcode": 54, "fields": 3},
}


def tokenize_line(line):
    """Split line into command and arguments."""
    line = line.split(";")[0].strip()
    if not line:
        return None
    parts = line.replace(",", " ").split()
    if not parts:
        return None
    return parts


def parse_asm(text):
    """Parse assembler text into intermediate representation."""
    text = text.replace("\ufeff", "")
    result = []
    for raw in text.splitlines():
        parts = tokenize_line(raw)
        if not parts:
            continue
        cmd = parts[0].upper()
        if cmd not in COMMANDS:
            raise ValueError("Unknown command: " + cmd)
        info = COMMANDS[cmd]
        args = parts[1:]
        if len(args) != info["fields"]:
            raise ValueError("Wrong arg count for " + cmd)
        parsed_args = []
        for a in args:
            if a.upper() in ("A", "B", "C"):
                parsed_args.append(("reg", a.upper()))
            else:
                parsed_args.append(("const", int(a, 0)))
        result.append({
            "command": cmd,
            "opcode": info["opcode"],
            "args": parsed_args,
        })
    return result


def print_test_ir(ir):
    """Print IR in test format (A=..., B=..., C=...)."""
    for item in ir:
        fields = ["A=" + str(item["opcode"])]
        for (kind, val) in item["args"][1:]:
            fields.append(str(val))
        print(", ".join(fields))


def encode_command(item):
    """Encode one command into binary bytes."""
    cmd = item["command"]
    opcode = item["opcode"]
    args = item["args"]
    b = int(args[1][1]) if isinstance(args[1][1], int) else 0
    c = int(args[2][1]) if isinstance(args[2][1], int) else 0

    if cmd == "LOAD_CONST":
        word = (opcode & 0x7F) | ((b & 0x7) << 7) | ((c & 0x3FFFF) << 10)
        return struct.pack("<I", word)
    elif cmd == "MEM_READ":
        word = (opcode & 0x7F) | ((b & 0x7) << 7) | ((c & 0x7) << 10)
        return struct.pack("<H", word)
    elif cmd == "MEM_WRITE" or cmd == "BSWAP":
        word = (opcode & 0x7F) | ((b & 0x7FFF) << 7) | ((c & 0x7) << 22)
        return struct.pack("<I", word)
    else:
        raise ValueError("Unknown command: " + cmd)


def assemble_to_binary(ir):
    """Convert IR to binary bytes."""
    out = bytearray()
    for item in ir:
        out.extend(encode_command(item))
    return bytes(out)


def print_hex(data):
    """Print bytes in hex format."""
    print(", ".join("0x{:02x}".format(b) for b in data))


def main():
    """Entry point for stages 1-2."""
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", help="Assembler source file")
    parser.add_argument("--binary", help="Output binary file")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if not os.path.exists(args.input_file):
        print("Error: file not found: " + args.input_file)
        sys.exit(1)

    with open(args.input_file, "r", encoding="utf-8") as f:
        text = f.read()

    ir = parse_asm(text)

    if args.test:
        print_test_ir(ir)

    binary = assemble_to_binary(ir)

    if args.test:
        print_hex(binary)

    if args.binary:
        with open(args.binary, "wb") as f:
            f.write(binary)
        print("Binary size: " + str(len(binary)) + " bytes")
    else:
        print("Parsed " + str(len(ir)) + " commands")


if __name__ == "__main__":
    main()