package com.ashenrealms.rpg.resources;

/**
 * Result status returned by resource mutation operations.
 */
public enum ResourceOperationResult {

    SUCCESS("Thao tác tài nguyên thành công."),
    INSUFFICIENT_RESOURCE("Không đủ tài nguyên hiện có."),
    INVALID_AMOUNT("Giá trị tài nguyên không hợp lệ."),
    RESOURCE_NOT_FOUND("Không tìm thấy dữ liệu tài nguyên của nhân vật."),
    ALREADY_FULL("Tài nguyên đã ở mức tối đa.");

    private final String message;

    ResourceOperationResult(String message) {
        this.message = message;
    }

    public String getMessage() {
        return message;
    }

    public boolean isSuccess() {
        return this == SUCCESS;
    }
}
