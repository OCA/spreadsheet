import {advanceTime, describe, expect, freezeTime, test} from "@odoo/hoot";
import {Model} from "@odoo/o-spreadsheet";
import {SpreadsheetTransportService} from "@spreadsheet_oca/spreadsheet/bundle/spreadsheet_renderer.esm";

describe.current.tags("headless");

function makeTransport() {
    const calls = [];
    const orm = {
        silent: {
            call: (model, method, args) => {
                calls.push(args[1]);
                return Promise.resolve(true);
            },
        },
    };
    const bus = {
        addChannel: () => true,
        deleteChannel: () => true,
        subscribe: () => () => true,
    };
    const transport = new SpreadsheetTransportService(
        orm,
        bus,
        "spreadsheet.spreadsheet",
        1
    );
    return {transport, calls};
}

test("presence: joined right away, cursor moves sent once", async () => {
    freezeTime();
    const {transport, calls} = makeTransport();
    const model = new Model(
        {},
        {transportService: transport, client: {id: "me", name: "me"}}
    );
    const sheetId = model.getters.getActiveSheetId();
    model.dispatch("CREATE_SHEET", {sheetId: "s2", position: 1, name: "Pivot"});
    model.dispatch("ACTIVATE_SHEET", {sheetIdFrom: sheetId, sheetIdTo: "s2"});
    model.selection.selectCell(1, 1);
    model.selection.selectCell(2, 2);
    model.selection.selectCell(3, 3);
    await advanceTime(1000);
    const presence = calls
        .filter((message) => message.type.startsWith("CLIENT_"))
        .map((message) => message.type);
    expect(presence).toEqual(["CLIENT_JOINED", "CLIENT_MOVED"]);
});
