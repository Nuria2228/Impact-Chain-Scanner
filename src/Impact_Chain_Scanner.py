# -*- coding: utf-8 -*-
"""
Impact Chain Scan 
====================================================

Author: Nuria Pantaleoni
Created on Tue Jan 27 10:06:33 2026
"""

# ===================== IMPORTS =====================
import pandas as pd
import networkx as nx
import re
import argparse

# ===================== DATA LOADING =====================
def load_kumu_data(elements_path, arrows_path):
    return (
        pd.read_csv(elements_path, delimiter=";", encoding="latin-1"),
        pd.read_csv(arrows_path, delimiter=";", encoding="latin-1"),)

# ===================== TEXT NORMALIZATION =====================
def normalize_text(s):
    if pd.isna(s):
        return s
    return re.sub(r"\s+", " ", str(s).strip())

def normalize_dataframe_strings(df):
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(normalize_text)
    return df

# ===================== CLEAN PRINT HELPERS =====================
def print_value_counts(series, label):
    df = series.value_counts().reset_index()
    df.columns = [label, "Count"]
    print(df.to_string(index=False))


def print_df(df):
    print(df.to_string(index=False))

# ===================== SECTION SEPARATORS (OPTION 1) =====================
def print_section(title):
    print("\n" + "=" * 80)
    print(title.upper())
    print("=" * 80 + "\n")

# ===================== GENERAL OVERVIEW =====================
# Print basic statistics about elements and connections, including counts by type and confidence levels.

def print_general_overview(elements_df, arrows_df):
    print_section("General overview")

    print(f"Number of elements: {len(elements_df)}")
    print_value_counts(elements_df["Type"], "Type")
    print()

    print(f"Number of connections: {len(arrows_df)}")
    print_value_counts(arrows_df["Type"], "Type")
    print()

    num_sources = (elements_df["References"].dropna().str.split("|").explode().str.strip().nunique())
    print(f"Number of sources: {num_sources}\n")

    print("Confidence elements:")
    print_value_counts(elements_df["Confidence"], "Confidence")
    print()

    print("Confidence connections:")
    print_value_counts(arrows_df["Confidence"], "Confidence")
    print()

# ===================== BOX GROUPING =====================
# Group elements by predefined types

def extract_box_groups(elements_df):
    return {k: elements_df.loc[elements_df["Type"] == k, "Label"].tolist()
        for k in ["Hazard","Impact","Exposure","Vulnerability","Adaptation Option",]}

# ===================== GRAPH + PATHS =====================
#Build a directed graph from elements and connections 
def build_directed_graph(elements_df, arrows_df):
    G = nx.DiGraph()
    for _, r in elements_df.iterrows():
        G.add_node(r["Label"], type=r["Type"])
    for _, r in arrows_df.iterrows():
        G.add_edge(r["From"], r["To"], relation=r["Type"])
    return G

#Extract all unique paths starting from hazards
def extract_unique_hazard_paths(G, hazards):
    all_paths = [p for h in hazards for t in G.nodes if h != t for p in nx.all_simple_paths(G, source=h, target=t)]
    all_paths = sorted(all_paths, key=len, reverse=True)
    filtered = []

    for p1 in all_paths:
        if not any(
            len(p2) > len(p1)
            and any(p2[i:i + len(p1)] == p1 for i in range(len(p2) - len(p1) + 1))
            for p2 in all_paths
        ):
            filtered.append(p1)
    return filtered

def build_paths_dataframe(paths):
    df = pd.DataFrame({"Hazard": [p[0] for p in paths],"Length": [len(p) for p in paths],"Path": [" -> ".join(p) for p in paths],})
    df["Exposure"] = df["Path"].apply(lambda x: x.split("->")[-1].strip())
    return df

# ===================== HAZARDS =====================
#Print statistics and breakdowns for hazard paths: Total paths / Single impact paths / Cascading impact paths / Counts by hazard, length, and hazard+length
def print_hazards(df):
    direct = df[df["Length"] == 3]
    indirect = df[df["Length"] > 3]

    print_section("Hazards")

    print(f"Total of unique paths: {len(df)}")
    print(f"Total single impact paths: {len(direct)}")
    print(f"Total cascading impact paths: {len(indirect)}\n")

    print("Paths by hazard:")
    h = (df["Hazard"].value_counts().to_frame("Count").assign(Percentage=lambda x: (x["Count"] / x["Count"].sum() * 100).round().astype(int)).reset_index().rename(columns={"index": "Hazard"}))
    print_df(h)
    print()

    print("Paths by length:")
    l = (df["Length"].value_counts().sort_index().to_frame("Count").assign(Percentage=lambda x: (x["Count"] / x["Count"].sum() * 100).round().astype(int)).reset_index().rename(columns={"index": "Length"}))
    print_df(l)
    print()

    print("Paths by hazard and length:")
    hl = df.groupby(["Hazard", "Length"]).size().reset_index(name="Count")
    print_df(hl)
    print()

    print("Single impact paths by hazard:")
    print_df(direct["Hazard"].value_counts().reset_index(name="Count").rename(columns={"index": "Hazard"}))
    print()

    print("Cascading impact paths by hazard:")
    print_df(indirect["Hazard"].value_counts().reset_index(name="Count").rename(columns={"index": "Hazard"}))
    print()

# ===================== IMPACTS =====================
# Analyze impacts and their connections from hazards, impacts, vulnerability, and adaptation options
def print_impacts(elements_df, arrows_df, groups):
    arrows_to_i = arrows_df[arrows_df["To"].isin(groups["Impact"])]

    H = arrows_to_i[arrows_to_i["From"].isin(groups["Hazard"])]
    I = arrows_to_i[arrows_to_i["From"].isin(groups["Impact"])]
    V = arrows_to_i[arrows_to_i["From"].isin(groups["Vulnerability"])]
    A = arrows_to_i[arrows_to_i["From"].isin(groups["Adaptation Option"])]

    print_section("Impacts")

    print("Number of impacts connected to each hazard:")
    print_df(H.groupby("From")["To"].nunique().reset_index(name="Count"))
    print()

    print("Impacts lead by Hazards:")
    print_df(H["To"].value_counts().head(3).reset_index(name="Count").rename(columns={"index": "To"}))
    print()

    print("Impacts lead by Impacts:")
    print_df(I["To"].value_counts().head(3).reset_index(name="Count").rename(columns={"index": "To"}))
    print()

    print("Impacts only lead by hazards:", ", ".join(sorted(set(H["To"]) - set(I["To"]) - set(V["To"]) - set(A["To"]))))
    print()

    print("Impacts exclusive to a single hazard:")
    ex = H.groupby("To")["From"].apply(set)
    for k, v in ex[ex.apply(len) == 1].items():
        print(f"{k}  <--  {list(v)[0]}")
    print()

    print("Impacts only lead by impacts:", ", ".join(sorted(set(I["To"]) - set(H["To"]) - set(V["To"]) - set(A["To"]))))
    print()

    I_only = I[~I["To"].isin(set(H["To"]) | set(V["To"]) | set(A["To"]))]
    ex_i = I_only.groupby("To")["From"].apply(set)
    print("Impacts exclusive to a single impact:")
    for k, v in ex_i[ex_i.apply(len) == 1].items():
        print(f"{k}  <--  {list(v)[0]}")
    print()

    print_section("Vulnerability and Adaptation Measures")

    print(f"Out of {len(arrows_to_i)} arrows to impacts:")
    print(f"  - {len(V)} from vulnerability")
    print(f"  - {len(A)} from adaptation options\n")

    print("Impacts connected to Vulnerability:")
    print_df(V["To"].value_counts().reset_index(name="Count").rename(columns={"index": "To"}))
    print()

    print("Impacts connected to Adaptation measures:")
    print_df(A["To"].value_counts().reset_index(name="Count").rename(columns={"index": "To"}))
    print()

# ===================== MULTI-HAZARD =====================
# Identify impact chains affected by multiple hazards
def print_multihazard(df):
    df["Path_no_hazard"] = df["Path"].apply(lambda x: " -> ".join(x.split(" -> ")[1:]))

    s = df.groupby("Path_no_hazard").agg(Num_Hazards=("Hazard", "nunique"),Hazards=("Hazard", lambda x: ", ".join(sorted(x.unique()))),)

    print_section("Multi-Hazard")
    print("Number of hazards producing the same impact chains:")

    print_df(s["Num_Hazards"].value_counts().reset_index(name="Num of identical impact sequences").rename(columns={"index": "Num_Hazards"}))
    print()

    combos = s["Hazards"].value_counts().reset_index(name="Count").rename(columns={"index": "Hazards"})
    print(f"Number of different hazard combinations: {len(combos)}")
    print_df(combos)
    print()

# ===================== MAIN =====================
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--elements", required=True, help="Path to elements CSV")
    parser.add_argument("--connections", required=True, help="Path to connections CSV")
    args = parser.parse_args()
    elements_df, arrows_df = load_kumu_data(args.elements, args.connections)

    elements_df = normalize_dataframe_strings(elements_df)
    arrows_df = normalize_dataframe_strings(arrows_df)

    print_general_overview(elements_df, arrows_df)

    groups = extract_box_groups(elements_df)
    G = build_directed_graph(elements_df, arrows_df)
    paths = extract_unique_hazard_paths(G, groups["Hazard"])
    df_paths = build_paths_dataframe(paths)

    print_hazards(df_paths)
    print_impacts(elements_df, arrows_df, groups)
    print_multihazard(df_paths)

if __name__ == "__main__":
    main()
