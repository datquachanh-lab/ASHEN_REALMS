package com.ashenrealms.rpg.character.recovery;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.List;

import static java.nio.file.StandardCopyOption.*;
import static java.nio.file.StandardOpenOption.*;

interface RecoveryStorageOps {
    enum Platform { POSIX, WINDOWS_NTFS }

    default Platform platform() {
        return java.io.File.separatorChar == '\\' ? Platform.WINDOWS_NTFS : Platform.POSIX;
    }
    default void checkpoint(String boundary) throws IOException {}
    default byte[] read(Path p) throws IOException { return Files.readAllBytes(p); }
    default boolean exists(Path p) throws IOException {
        try { Files.readAttributes(p, java.nio.file.attribute.BasicFileAttributes.class); return true; }
        catch (NoSuchFileException absent) { return false; }
    }
    default List<Path> entries(Path directory, String prefix) throws IOException {
        try (var stream = Files.list(directory)) {
            return stream.filter(p -> p.getFileName().toString().startsWith(prefix)).sorted().toList();
        }
    }
    default void write(Path p, byte[] bytes, boolean append) throws IOException {
        try (var channel = FileChannel.open(p, CREATE, WRITE, append ? APPEND : TRUNCATE_EXISTING)) {
            var b = ByteBuffer.wrap(bytes);
            while (b.hasRemaining()) channel.write(b);
            channel.force(true);
        }
    }
    default void truncate(Path p, long length) throws IOException {
        try (var channel = FileChannel.open(p, WRITE)) { channel.truncate(length); channel.force(true); }
    }
    default void move(Path from, Path to, boolean fallbackSafe) throws IOException {
        try { Files.move(from, to, ATOMIC_MOVE, REPLACE_EXISTING); }
        catch (AtomicMoveNotSupportedException ex) {
            if (!fallbackSafe) throw ex;
            Files.move(from, to, REPLACE_EXISTING);
        }
    }
    default void remove(Path p) throws IOException { Files.deleteIfExists(p); }
    default boolean syncDirectory(Path dir) {
        if (platform() == Platform.WINDOWS_NTFS) return false;
        try (var channel = FileChannel.open(dir, READ)) { channel.force(true); return true; }
        catch (IOException | UnsupportedOperationException ex) { return false; }
    }
}
