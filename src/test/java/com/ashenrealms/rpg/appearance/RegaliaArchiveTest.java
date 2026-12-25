package com.ashenrealms.rpg.appearance;

import java.io.IOException;
import java.io.RandomAccessFile;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class RegaliaArchiveTest {
    @TempDir Path root;

    @Test void huntRejectsSameSizeSubstitution() throws Exception {
        Path zip=root.resolve("AshenRoyalRegalia.zip");
        try(var file=new RandomAccessFile(zip.toFile(),"rw")){file.setLength(76_821_854);}
        assertEquals("Unexpected Regalia SHA-256",assertThrows(IOException.class,()->R4Appearance.loadRegalia(zip)).getMessage());
    }

    @Test void ndcRejectsSameSizeSubstitution() throws Exception {
        Path zip=root.resolve("AshenRoyalRegalia.zip");
        try(var file=new RandomAccessFile(zip.toFile(),"rw")){file.setLength(76_821_868);}
        assertEquals("Unexpected Regalia SHA-256",assertThrows(IOException.class,()->R4Appearance.loadRegalia(zip)).getMessage());
    }

    @Test void atlasRejectsSameSizeSubstitution() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
            file.setLength(76_289_396);
        }
        assertEquals("Unexpected Regalia SHA-256",
                assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
    }

    @Test void oversizedFilesDoNotOpenTheLargePackException() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        for (long length : new long[]{32L * 1024 * 1024 + 1, 74_844_834, 74_844_836, 74_853_263, 74_853_265, 74_865_782, 74_865_784}) {
            try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
                file.setLength(length);
            }
            assertEquals("Large Regalia archive",
                    assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
        }
    }

    @Test void matchingSizeAloneIsNotApproval() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
            file.setLength(74_844_835);
        }
        assertEquals("Unexpected Regalia SHA-256",
                assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
    }

    @Test void bladeGripRequiresItsOwnDigest() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
            file.setLength(74_853_264);
        }
        assertEquals("Unexpected Regalia SHA-256",
                assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
    }

    @Test void grip07RejectsSameSizeSubstitution() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
            file.setLength(74_865_783);
            file.writeInt(0x504b0304);
        }
        assertEquals("Unexpected Regalia SHA-256",
                assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
    }

    @Test void grip08AcceptsNeitherNearbySizesNorSubstituteContent() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        for (long length : new long[]{74_865_776, 74_865_777, 74_865_778}) {
            try (var file = new RandomAccessFile(zip.toFile(), "rw")) {
                file.setLength(length);
                file.writeInt(0x504b0304);
            }
            assertEquals(length == 74_865_777 ? "Unexpected Regalia SHA-256" : "Large Regalia archive",
                    assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
        }
    }

    @Test void grip09RequiresBothSizeAndContent() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        for (long length : new long[]{74_865_828,74_865_829,74_865_830}) {
            try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
                file.setLength(length);
                file.writeInt(0x504b0304);
            }
            assertEquals(length == 74_865_829 ? "Unexpected Regalia SHA-256" : "Large Regalia archive",
                    assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
        }
    }

    @Test void compassRequiresBothSizeAndContent() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        for (long length : new long[]{74_892_937,74_892_938,74_892_939}) {
            try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
                file.setLength(length);
                file.writeInt(0x504b0304);
            }
            assertEquals(length == 74_892_938 ? "Unexpected Regalia SHA-256" : "Large Regalia archive",
                    assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
        }
    }

    @Test void nexusLandmarksRequireBothSizeAndContent() throws Exception {
        Path zip = root.resolve("AshenRoyalRegalia.zip");
        for (long length : new long[]{74_903_056,74_903_057,74_903_058}) {
            try (var file = new RandomAccessFile(zip.toFile(),"rw")) {
                file.setLength(length);
                file.writeInt(0x504b0304);
            }
            assertEquals(length == 74_903_057 ? "Unexpected Regalia SHA-256" : "Large Regalia archive",
                    assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
        }
    }

    @Test void smallFilesStillRequireApprovedContent() throws Exception {
        Path zip = Files.write(root.resolve("AshenRoyalRegalia.zip"),new byte[]{1,2,3});
        assertEquals("Unexpected Regalia SHA-1",
                assertThrows(IOException.class, () -> R4Appearance.loadRegalia(zip)).getMessage());
    }
}
