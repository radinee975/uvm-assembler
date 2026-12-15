"""Interpreter for UVM, stage 3-4, with debug output."""
import sys
import os
import struct
import argparse
import csv

MEMORY_SIZE = 256


def decode_command(data, pos):
    """Decode one command from binary data."""
    opcode = data[pos] & 0x7F
    if opcode == 45:
        word = struct.unpack("<I", data[pos:pos+4])[0]
        b = (word >> 7) & 0x7
        c = (word >> 10) & 0x3FFFF
        return {"cmd": "LOAD_CONST", "b": b, "c": c}, pos + 4
    elif opcode == 42:
        word = struct.unpack("<H", data[pos:pos+2])[0]
        b = (word >> 7) & 0x7
        c = (word >> 10) & 0x7
        return {"cmd": "MEM_READ", "b": b, "c": c}, pos + 2
    elif opcode == 34:
        word = struct.unpack("<I", data[pos:pos+4])[0]
        b = (word >> 7) & 0x7FFF
        c = (word >> 22) & 0x7
        return {"cmd": "MEM_WRITE", "b": b, "c": c}, pos + 4
    elif opcode == 54:
        word = struct.unpack("<I", data[pos:pos+4])[0]
        b = (word >> 7) & 0x7FFF
        c = (word >> 22) & 0x7
        return {"cmd": "BSWAP", "b": b, "c": c}, pos + 4
    else:
        raise ValueError("Unknown opcode: " + str(opcode))


def execute_command(cmd, regs, memory):
    """Execute decoded command."""
    name = cmd["cmd"]
    b = cmd["b"]
    c = cmd["c"]
    if name == "LOAD_CONST":
        regs["B"] = b
        regs["C"] = c
    elif name == "MEM_READ":
        regs["C"] = memory[regs["B"]]
    elif name == "MEM_WRITE":
        memory[c] = b & 0xFF
    elif name == "BSWAP":
        val = memory[c]
        memory[c] = ((val & 0x0F) << 4) | ((val & 0xF0) >> 4)


def save_dump(memory, filename, start, end):
    """Save memory dump to CSV."""
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["address", "value"])
        for addr in range(start, end + 1):
            writer.writerow([addr, memory[addr]])


def main():
    """Entry point."""
    parser = argparse.ArgumentParser()
    parser.add_argument("binary_file")
    parser.add_argument("--dump")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=15)
    args = parser.parse_args()

    with open(args.binary_file, "rb") as f:
        data = f.read()

    regs = {"A": 0, "B": 0, "C": 0}
    memory = [0] * MEMORY_SIZE

    pos = 0
    while pos < len(data):
        cmd, pos = decode_command(data, pos)
        print("CMD:", cmd)
        execute_command(cmd, regs, memory)

    if args.dump:
        save_dump(memory, args.dump, args.start, args.end)
        print("Dump saved")


if __name__ == "__main__":
    main()