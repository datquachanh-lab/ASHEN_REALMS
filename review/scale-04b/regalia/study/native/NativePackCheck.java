package com.ashenrealms.rpg.appearance;
import java.nio.file.*;
import java.io.IOException;
import java.net.URI;
import java.util.Arrays;
import java.util.HexFormat;
import java.security.MessageDigest;

public class NativePackCheck {
    public static void main(String[] paths) throws Exception {
        for (String file:paths) {
            byte[] bytes = Files.readAllBytes(Path.of(file));
            String hash = R4Appearance.approvedRegaliaHash(bytes);
            try (var pack = new R4Pack(0,bytes);
                 var input = URI.create(pack.regaliaUrl()).toURL().openStream()) {
                byte[] received = input.readAllBytes();
                if (!Arrays.equals(received,bytes) ||
                        !hash.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-1").digest(received))))
                    throw new AssertionError();
            }
            bytes[0]^=1;
            try {
                R4Appearance.approvedRegaliaHash(bytes);
                throw new AssertionError("Unexpected pack accepted");
            } catch (IOException rejected) {
                System.out.println(hash+" localhost bytes verified, modified archive rejected");
            }
        }
    }
}
