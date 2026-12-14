"use client";
// 생성형 UI 표 (FR-11, 설계 10.5). 서버 검사기를 통과한 프로그램만 받는다. 값 칸의 "C<n>"은 그 턴의 calc_values에서
// 찾아 서버가 채운 표시값을 그린다. 브라우저는 값을 계산하지 않는다. 렌더러가 오류를 알리면 칸 전체를 숨긴다(이중 안전).
import { createContext, useContext, useState } from "react";
import { createLibrary, defineComponent, Renderer, type OpenUIError } from "@openuidev/react-lang";
import { z } from "zod";

export type CalcValue = { calc_id: string; display: string; status: string };
export type CalcValues = Record<string, CalcValue>;

const Values = createContext<CalcValues>({});

function ValueCell({ cell }: { cell: string }) {
  const value = useContext(Values)[cell];
  return (
    <td data-calc={value.calc_id} title={`계산 기록 ${value.calc_id}`}>
      {value.display}
    </td>
  );
}

const CalcTable = defineComponent({
  name: "CalcTable",
  description: "계산 기록 표. 행의 첫 칸은 이름표, 나머지 칸은 계산 표의 행 번호(C1 같은)",
  props: z.object({
    title: z.string(),
    columns: z.array(z.string()),
    rows: z.array(z.array(z.string())),
  }),
  component: ({ props }) => (
    <table data-testid="calc-table" className="calc-table">
      <caption>{props.title}</caption>
      <thead>
        <tr>
          {props.columns.map((c, i) => (
            <th key={i} scope="col">
              {c}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {props.rows.map((row, i) => (
          <tr key={i}>
            <th scope="row">{row[0]}</th>
            {row.slice(1).map((cell, j) => (
              <ValueCell key={j} cell={cell} />
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  ),
});

const Panel = defineComponent({
  name: "Panel",
  description: "뿌리. 자식은 CalcTable만",
  props: z.object({ children: z.array(CalcTable.ref) }),
  component: ({ props, renderNode }) => <div className="genui-panel">{renderNode(props.children)}</div>,
});

const library = createLibrary({ id: "thesisflow", root: "Panel", components: [Panel, CalcTable] });

function referencedCells(program: string): string[] {
  return (program.match(/"C\d+"/g) ?? []).map((quoted) => quoted.slice(1, -1));
}

export function GenUITable({ program, values }: { program: string; values: CalcValues }) {
  const [failed, setFailed] = useState(false);
  if (failed || referencedCells(program).some((cell) => !values[cell])) return null;
  const onError = (errors: OpenUIError[]) => {
    if (errors.some((e) => e.severity !== "warning")) setFailed(true);
  };
  return (
    <section className="genui" aria-label="계산 기록 비교 표">
      <Values.Provider value={values}>
        <Renderer response={program} library={library} onError={onError} />
      </Values.Provider>
      <p className="genui-note">표의 값은 코드가 공시 XBRL에서 계산한 기록입니다. 칸에 마우스를 올리면 계산 기록 번호가 보입니다.</p>
    </section>
  );
}
