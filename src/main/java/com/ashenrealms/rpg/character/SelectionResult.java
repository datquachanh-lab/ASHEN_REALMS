package com.ashenrealms.rpg.character;

/**
 * Outcome status for Race and Class selection operations.
 */
public enum SelectionResult {

    SUCCESS("Lựa chọn đã được lưu thành công."),
    ALREADY_SELECTED("Bạn đã hoàn thành lựa chọn này trước đó."),
    INVALID_SELECTION("Lựa chọn không hợp lệ."),
    RACE_REQUIRED("Bạn cần chọn Chủng tộc trước khi chọn Class."),
    TUTORIAL_NOT_COMPLETED("Bạn phải hoàn thành hướng dẫn tại Tầng 1 (Valthera) trước khi chọn Class."),
    LEVEL_TOO_LOW("Cấp độ hiện tại chưa đủ để chọn Class."),
    CHARACTER_NOT_LOADED("Dữ liệu nhân vật chưa sẵn sàng. Vui lòng thử lại sau giây lát."),
    DUPLICATE_CHARACTER("Nhân vật với UUID này đã tồn tại trong cơ sở dữ liệu."),
    DATABASE_ERROR("Đã xảy ra lỗi cơ sở dữ liệu khi lưu nhân vật.");

    private final String message;

    SelectionResult(String message) {
        this.message = message;
    }

    public String getMessage() {
        return message;
    }

    public boolean isSuccess() {
        return this == SUCCESS;
    }
}
